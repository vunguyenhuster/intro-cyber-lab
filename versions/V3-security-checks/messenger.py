###############################################################################
# Double Ratchet messenger implementation for the IT4010E lab.
###############################################################################
from lib import (
    gen_random_salt,
    generate_eg,
    compute_dh,
    verify_with_ecdsa,
    hmac_to_aes_key,
    hmac_to_hmac_key,
    hkdf,
    encrypt_with_gcm,
    decrypt_with_gcm,
    gov_encryption_data_str,
)


class MessengerClient:
    """A small in-order Double Ratchet client for the supplied lab API."""

    MAX_SKIP = 1000

    def __init__(self, cert_authority_public_key: bytes, gov_public_key: bytes):
        self.ca_public_key = cert_authority_public_key
        self.gov_public_key = gov_public_key
        self.conns = {}
        self.certs = {}
        self._identity = None

    def generate_certificate(self, username: str) -> dict:
        """Create this client's long-term DH identity and public certificate."""
        if not isinstance(username, str) or not username:
            raise ValueError("username must be a non-empty string")
        self._identity = generate_eg()
        return {"username": username, "public_key": self._identity["public"]}

    def receive_certificate(self, certificate: dict, signature: bytes) -> None:
        """Verify a CA signature before storing a peer certificate."""
        if (
            not isinstance(certificate, dict)
            or not isinstance(certificate.get("username"), str)
            or not certificate.get("username")
            or not isinstance(certificate.get("public_key"), bytes)
            or not isinstance(signature, bytes)
        ):
            raise ValueError("Tampering detected!")
        try:
            valid = verify_with_ecdsa(
                self.ca_public_key, str(certificate), signature
            )
        except Exception as exc:
            raise ValueError("Tampering detected!") from exc
        if not valid:
            raise ValueError("Tampering detected!")
        self.certs[certificate["username"]] = dict(certificate)

    @staticmethod
    def _kdf_root(root_key: bytes, dh_secret: bytes):
        """Derive (new root key, chain key) using the supplied HKDF helper."""
        return hkdf(root_key, dh_secret, "DoubleRatchet")

    @staticmethod
    def _kdf_chain(chain_key: bytes):
        """Derive independent one-message and next-chain keys."""
        message_key = hmac_to_aes_key(chain_key, "message key")
        next_chain_key = hmac_to_hmac_key(chain_key, "chain key")
        return message_key, next_chain_key

    def _new_state(self, name: str, sending_first: bool):
        if self._identity is None:
            raise ValueError("Generate your own certificate before messaging")
        if name not in self.certs:
            raise ValueError(f"No verified certificate for {name}")

        peer_public = self.certs[name]["public_key"]
        root = compute_dh(self._identity["private"], peer_public)
        if sending_first:
            local = generate_eg()
            root, send_chain = self._kdf_root(
                root, compute_dh(local["private"], peer_public)
            )
            return {
                "rk": root,
                "ratchet_private": local["private"],
                "ratchet_public": local["public"],
                "remote_ratchet_public": peer_public,
                "send_ck": send_chain,
                "recv_ck": None,
                "Ns": 0,
                "Nr": 0,
                "PN": 0,
                "skipped": {},
            }

        # Per Signal section 3.3, the initial receiver ratchet key is its
        # certificate key; the first incoming DH public key creates recv chain.
        return {
            "rk": root,
            "ratchet_private": self._identity["private"],
            "ratchet_public": self._identity["public"],
            "remote_ratchet_public": None,
            "send_ck": None,
            "recv_ck": None,
            "Ns": 0,
            "Nr": 0,
            "PN": 0,
            "skipped": {},
        }

    def _skip_message_keys(self, state, until: int) -> None:
        """Derive and retain bounded keys preceding the message being opened."""
        if state["recv_ck"] is None:
            if until != state["Nr"]:
                raise ValueError("Missing message keys cannot be derived")
            return
        if until < state["Nr"]:
            raise ValueError("Invalid message counter")
        if until - state["Nr"] + len(state["skipped"]) > self.MAX_SKIP:
            raise ValueError("Too many skipped messages")
        while state["Nr"] < until:
            mk, state["recv_ck"] = self._kdf_chain(state["recv_ck"])
            state["skipped"][(state["remote_ratchet_public"], state["Nr"])] = mk
            state["Nr"] += 1

    def _dh_ratchet(self, state, remote_public: bytes) -> None:
        """Update receive and send chains after a new peer DH public key."""
        state["PN"] = state["Ns"]
        state["Ns"] = 0
        state["Nr"] = 0
        state["remote_ratchet_public"] = remote_public

        recv_secret = compute_dh(state["ratchet_private"], remote_public)
        state["rk"], state["recv_ck"] = self._kdf_root(
            state["rk"], recv_secret
        )

        local = generate_eg()
        send_secret = compute_dh(local["private"], remote_public)
        state["rk"], state["send_ck"] = self._kdf_root(
            state["rk"], send_secret
        )
        state["ratchet_private"] = local["private"]
        state["ratchet_public"] = local["public"]

    def send_message(self, name: str, plaintext: str):
        """Encrypt a message and attach a per-message government key copy."""
        if not isinstance(plaintext, str):
            raise TypeError("plaintext must be a string")
        if name not in self.conns:
            self.conns[name] = self._new_state(name, sending_first=True)
        state = self.conns[name]
        if state["send_ck"] is None:
            raise ValueError("Sending chain has not been established")

        message_key, next_chain_key = self._kdf_chain(state["send_ck"])
        receiver_iv = gen_random_salt()

        gov_pair = generate_eg()
        gov_secret = compute_dh(gov_pair["private"], self.gov_public_key)
        gov_key = hmac_to_aes_key(gov_secret, gov_encryption_data_str)
        iv_gov = gen_random_salt()

        header = {
            "ratchet_pub": state["ratchet_public"],
            "receiver_iv": receiver_iv,
            "v_gov": gov_pair["public"],
            "c_gov": encrypt_with_gcm(gov_key, message_key, iv_gov),
            "iv_gov": iv_gov,
            "n": state["Ns"],
            "pn": state["PN"],
        }
        ciphertext = encrypt_with_gcm(
            message_key, plaintext, receiver_iv, str(header)
        )
        state["send_ck"] = next_chain_key
        state["Ns"] += 1
        return header, ciphertext

    def receive_message(self, name: str, message) -> str:
        """Authenticate and decrypt one in-order or previously skipped message."""
        if self._identity is None:
            raise ValueError("Generate your own certificate before messaging")
        if name not in self.certs:
            raise ValueError(f"No verified certificate for {name}")
        try:
            header, ciphertext = message
            if not isinstance(header, dict):
                raise TypeError("header must be a dictionary")
            remote_public = header["ratchet_pub"]
            receiver_iv = header["receiver_iv"]
            header["v_gov"]
            header["c_gov"]
            header["iv_gov"]
            msg_num = header.get("n", 0)
            prev_chain_len = header.get("pn", 0)
            if (
                type(msg_num) is not int
                or type(prev_chain_len) is not int
                or min(msg_num, prev_chain_len) < 0
            ):
                raise ValueError("invalid message counters")
        except (TypeError, KeyError, ValueError) as exc:
            raise ValueError("Malformed message") from exc

        # Clone mutable state; commit only after successful GCM verification.
        if name in self.conns:
            state = dict(self.conns[name])
            state["skipped"] = dict(state["skipped"])
        else:
            state = self._new_state(name, sending_first=False)

        skipped_id = (remote_public, msg_num)
        if skipped_id in state["skipped"]:
            mk = state["skipped"][skipped_id]
            plaintext = decrypt_with_gcm(mk, ciphertext, receiver_iv, str(header))
            del state["skipped"][skipped_id]
            self.conns[name] = state
            return plaintext

        if remote_public != state["remote_ratchet_public"]:
            self._skip_message_keys(state, prev_chain_len)
            self._dh_ratchet(state, remote_public)

        if msg_num < state["Nr"]:
            raise ValueError("Message key already consumed")
        self._skip_message_keys(state, msg_num)
        if state["recv_ck"] is None:
            raise ValueError("Receiving chain has not been established")

        mk, next_chain_key = self._kdf_chain(state["recv_ck"])
        plaintext = decrypt_with_gcm(mk, ciphertext, receiver_iv, str(header))
        state["recv_ck"] = next_chain_key
        state["Nr"] += 1
        self.conns[name] = state
        return plaintext
