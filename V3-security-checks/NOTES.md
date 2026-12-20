# V3 — Verification (no code change)

**Prompt:** “Mutate each header field and ciphertext in a copied message. Check rejection, state rollback, replay, and whether the original packet still decrypts.”

**Code:** Same as V2. No source defect was reproduced, so code was not changed just to create a version.

**Verify:** `python tamper_experiment.py` and inspect `evidence/final-header-mutations.txt`.

**Result:** Mutations to `ratchet_pub`, `receiver_iv`, `v_gov`, `c_gov`, `iv_gov`, `n`, and `pn` were rejected. The original packet decrypted after each failed attempt. Ciphertext mutation and replay were rejected too.

**Evaluation:** These checks support header authentication and transactional receive for the tested cases. This is not an independent cryptographic audit.
