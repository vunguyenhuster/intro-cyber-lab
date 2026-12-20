# V2 — Double Ratchet messaging

**Prompt:** “Implement session setup from the handout, root KDF, chain KDF, AES-GCM with full header as AAD, government ephemeral DH wrapping of each message key, replay/tamper rejection, and transactional receive. Do not edit lib.py or tests. Run the whole suite.”

**Code:** Added per-peer ratchet state, DH ratchet steps, one-use message keys, fresh IVs, government key copy, and replay/skipped-key handling.

**Verify:** `python win_test_runner.py`.

**Result:** 18 tests passed; `evidence/v2-full-tests.txt`. The last two tests are marked extra credit; test 18 includes delayed delivery across a DH ratchet.

**Evaluation / next step:** Required send/receive flow passes. Next, mutate header and ciphertext fields and check that failed authentication does not advance state.
