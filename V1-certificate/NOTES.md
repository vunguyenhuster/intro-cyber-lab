# V1 — Certificate

**Prompt:** “Dùng `generate_eg()` tạo identity keypair và certificate có `username`/`public_key`. Verify CA signature trên `str(certificate)`; chỉ lưu cert hợp lệ. Chạy 2 test certificate.”

**Code:** Implemented `generate_certificate()` and `receive_certificate()`.

**Verify:** Test 01 (valid certificate) and test 06 (reject invalid signature).

**Result:** 2 passed; see `evidence/v1-certificate-test.txt`.

**Evaluation / next step:** Certificate path works; messaging methods are still unimplemented. Continue with session setup and encryption.
