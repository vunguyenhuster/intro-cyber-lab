"""Small reproducible tamper/transaction experiment using supplied primitives."""
import sys
import types
shim = types.ModuleType("timeout_decorator")
shim.timeout = lambda seconds: (lambda function: function)
sys.modules["timeout_decorator"] = shim
sys.path.insert(0, "tests")
import test_messenger as tests
from lib import generate_ecdsa, generate_eg, sign_with_ecdsa
from messenger import MessengerClient

ca = generate_ecdsa()
gov = generate_eg()
alice = MessengerClient(ca["public"], gov["public"])
bob = MessengerClient(ca["public"], gov["public"])
alice_cert = alice.generate_certificate("alice")
bob_cert = bob.generate_certificate("bob")
alice.receive_certificate(bob_cert, sign_with_ecdsa(ca["private"], str(bob_cert)))
bob.receive_certificate(alice_cert, sign_with_ecdsa(ca["private"], str(alice_cert)))
original = alice.send_message("bob", "authenticated payload")
header, ciphertext = original
before = dict(bob.conns)
modified_header = dict(header)
modified_header["receiver_iv"] = bytes([header["receiver_iv"][0] ^ 1]) + header["receiver_iv"][1:]
try:
    bob.receive_message("alice", (modified_header, ciphertext))
except Exception as exc:
    print("tampered header rejected:", type(exc).__name__)
else:
    raise AssertionError("tampered header was accepted")
print("receiver state unchanged after rejection:", bob.conns == before)
print("original message still decrypts:", bob.receive_message("alice", original))
print("government decrypts:", tests.gov_decrypt(gov["private"], original))

# Flip a ciphertext byte while preserving the original header/IV/tag tuple shape.
ct, tag = ciphertext
mutated_ct = (bytes([ct[0] ^ 1]) + ct[1:], tag) if ct else (ct, bytes([tag[0] ^ 1]) + tag[1:])
state_before_ciphertext_failure = dict(bob.conns)
try:
    bob.receive_message("alice", (header, mutated_ct))
except Exception as exc:
    print("tampered ciphertext rejected:", type(exc).__name__)
else:
    raise AssertionError("tampered ciphertext was accepted")
print("state unchanged after ciphertext rejection:", bob.conns == state_before_ciphertext_failure)
try:
    bob.receive_message("alice", original)
except Exception as exc:
    print("replay rejected:", type(exc).__name__)
else:
    raise AssertionError("replayed message was accepted")

# Measure retained per-contact state after an in-order single-direction stream.
carol = MessengerClient(ca["public"], gov["public"])
carol_cert = carol.generate_certificate("carol")
alice.receive_certificate(carol_cert, sign_with_ecdsa(ca["private"], str(carol_cert)))
carol.receive_certificate(alice_cert, sign_with_ecdsa(ca["private"], str(alice_cert)))
for i in range(100):
    packet = alice.send_message("carol", f"bounded-{i}")
    assert carol.receive_message("alice", packet) == f"bounded-{i}"
state = carol.conns["alice"]
print("100-message stream counters:", state["Ns"], state["Nr"], "skipped", len(state["skipped"]))
print("retained state keys:", sorted(state.keys()))

# Mutate each required/authenticated header field independently.
header_keys = ["ratchet_pub", "receiver_iv", "v_gov", "c_gov", "iv_gov", "n", "pn"]
for key in header_keys:
    packet = alice.send_message("bob", "field-check-" + key)
    h, c = packet
    changed = dict(h)
    value = changed[key]
    if isinstance(value, bytes):
        changed[key] = bytes([value[0] ^ 1]) + value[1:]
    elif isinstance(value, tuple):
        body, tag = value
        changed[key] = (bytes([body[0] ^ 1]) + body[1:], tag) if body else (body, bytes([tag[0] ^ 1]) + tag[1:])
    elif isinstance(value, int):
        changed[key] = value + 1
    else:
        raise AssertionError(f"unexpected field type: {key}")
    # Bob's attempted receive must reject; Alice is only sending and can
    # continue to create the next packet with its correctly advanced send ck.
    try:
        bob.receive_message("alice", (changed, c))
    except Exception as exc:
        print(f"header field {key} mutation rejected:", type(exc).__name__)
    else:
        raise AssertionError(f"header field {key} mutation was accepted")
    # Since each failed receive is transactional, the unchanged packet works.
    print(f"header field {key} original retry:", bob.receive_message("alice", packet))
