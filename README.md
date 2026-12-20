# Double Ratchet lab — version history

Only the requested development trail is kept here: each version has `messenger.py` and short notes describing the prompt, the test, the result, and the next fix.

- `V0-starter/` — untouched starter implementation; baseline test fails at `NotImplementedError`.
- `V1-certificate/` — certificate generation and signature verification; focused certificate tests pass.
- `V2-double-ratchet/` — full messaging implementation; suite passes.
- `V3-security-checks/` — same source as V2 because this stage found no code defect; notes record tamper/replay tests.

The final/current implementation is in `V3-security-checks/messenger.py`. The repository’s commit history is intentionally short and clear; each commit says what changed.
