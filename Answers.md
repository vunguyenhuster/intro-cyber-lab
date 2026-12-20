# Answers — Double Ratchet Chat Lab

> Draft generated from the lab handout and this workspace's local experiment. Please review and put group/member information into Members.txt before submission.

## 1. DH ratchet once every ten messages

Yes, an eavesdropper who never steals a key still cannot feasibly distinguish encrypted messages from random under the security assumptions of the encryption and key-derivation functions. Between DH updates, the symmetric chain ratchets to a fresh one-time message key for each message, so the receiver's current message key does not repeat. Less frequent DH updates do not expose plaintext to a passive observer, but they reduce how often the protocol can recover from a later compromise and increase the amount of state exposed if chain state is stolen.

## 2. Never change DH keys

The symmetric ratchet can still provide some forward secrecy for past message keys if old chain/message keys are securely erased. However, without new DH contributions, compromise of the current chain/root state can let an attacker derive future keys on that chain, so break-in recovery is lost. Keeping DH keys forever also makes compromise of long-term material more damaging.

## 3. Longest sending chains

Alice's longest sending chain is 2 messages: messages 1 and 2 are consecutive Alice sends before Bob replies. Bob's longest is 1 message: he sends message 3, receives Alice's message 4, then sends message 5. A DH ratchet step is triggered when a party receives a new ratchet public key, so Bob's message 5 follows Alice's ratchet step. (If the course defines “sending chain” strictly as messages before receiving a peer message, state this convention when presenting.)

## 4. Security property in the locker-code scenario

This is forward secrecy. Message 3's message key is derived from an earlier chain key and is erased as the receive chain advances. Stealing Alice's current state just before she sends message 4 does not reconstruct the already deleted key needed for Bob's earlier locker-code message. (The stated deletion of Bob's message from Alice's UI is not itself the cryptographic reason.)

## 5. Government access risks

Criminals may avoid the monitored application, use a different encryption tool, or exchange information offline, so a government decryption facility may not give access to their communications. For normal users, the government key and the escrow mechanism become high-value targets: compromise or abuse could expose many message keys, create surveillance risk, and reduce confidence in end-to-end privacy.

## 6. ECDSA vs RSA benchmark

The provided `src/question_6_code.py` was run once in this environment (Python 3.12.6, supplied PyCryptodome 3.20.0, same machine). Raw output is saved as `question6-benchmark.txt`.

| Algorithm | Key generation | Signing | Signature length | Verification |
|---|---:|---:|---:|---:|
| ECDSA P-384 (one run) | 1.74 ms | 2.50 ms | 96 bytes | 2.43 ms |
| RSA-4096 PSS (one run) | 1204.53 ms | 20.33 ms | 512 bytes | 1.80 ms |

This one-run microbenchmark is noisy and hardware/runtime dependent. It suggests ECDSA generated keys and signed faster and produced shorter signatures in this run, while RSA verification was slightly faster. It is not a universal performance guarantee.
