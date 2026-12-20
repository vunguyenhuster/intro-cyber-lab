# Lab submission

## Exactly three requested deliverables

- `src/messenger.py` — implementation; starter handout says to edit this file only.
- `Answers.pdf` — all six lab questions, including the measured ECDSA/RSA comparison.
- `Members.txt` — fill in actual group names and student IDs before handing in.

These three files are also bundled in `lab-submission.zip`. There is no slide deck in the current project snapshot.

## Simple R&D evidence for review/screenshots

- `RND_LOG.md` — short plain-language stages: prompt/question, code change, test, result, evaluation and next adjustment.
- `final-test-console.txt` — readable full test output, suitable for opening on screen and screenshotting.
- `final-header-mutations.txt` — each required header field mutation and rejection/retry result.
- `baseline-test.txt`, `v1-certificate-test.txt`, `v2-full-tests.txt`, `v2-tamper-output.txt`, `v3-security-experiments.txt`, `question6-benchmark.txt` — earlier genuine experiment captures.
- `win_test_runner.py` — needed on Windows because supplied timeout_decorator requires SIGALRM. It disables timeout wrapping only; tests and cryptographic source are unchanged.

Final verification: 18 tests pass. The suite's timeout enforcement is not tested under the Windows shim. Before submission: fill Members.txt, and read/understand the source and Answers.pdf so the group can explain them.
