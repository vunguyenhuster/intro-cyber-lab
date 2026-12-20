# Double Ratchet Lab — R&D log

Ngắn gọn: mỗi version ghi **mục tiêu → prompt/câu hỏi → code đổi gì → verify → kết quả/đánh giá → bước tiếp**. Các prompt dưới đây là prompt kỹ thuật được ghi cho từng bước làm việc, không phải ảnh chụp hay bản chép nguyên văn hội thoại.

## Review đề

Đề yêu cầu chỉ viết code trong `src/messenger.py`, hoàn thiện certificate và 4 hàm certificate/send/receive; dùng primitive trong `lib.py`; Double Ratchet; AES-GCM với header làm AAD; thêm government copy của message key; xóa key cũ; test bằng `tests/test_messenger.py`. Hai test cuối được đánh dấu extra credit.

## V0 — Starter chưa implement
- **Prompt:** “Đọc đề, API lib.py và test. Xác định hàm còn thiếu; chạy baseline trước khi sửa.”
- **Đổi gì:** chưa sửa code; xem trạng thái starter.
- **Verify:** `python tests/test_messenger.py`.
- **Kết quả:** 18 test error khi setup vì `generate_certificate()` là `NotImplementedError`. Raw output: `baseline-test.txt`. Script gốc in FAILED nhưng exit code 0.
- **Đánh giá → bước tiếp:** mọi ca đều kẹt ở certificate; làm certificate trước.
- **Git:** `v0-baseline`, commit `e339a3a`.

## V1 — Certificate
- **Prompt:** “Dùng generate_eg tạo identity keypair và certificate username/public_key. Verify CA signature trên str(certificate); chỉ lưu certificate hợp lệ. Chạy hai test certificate.”
- **Đổi gì:** `generate_certificate()` và `receive_certificate()`.
- **Verify:** test 01 import cert và test 06 reject signature sai.
- **Kết quả:** 2 tests pass; `v1-certificate-test.txt`.
- **Đánh giá → bước tiếp:** xác thực peer hoạt động, messaging chưa implement; làm session và message.
- **Git:** `v1-certificates`, commit `e459a29`.

## V2 — Message + Double Ratchet
- **Prompt:** “Implement session init theo handout, root KDF, chain KDF, header AAD, government ephemeral DH wrap, replay/tamper rejection và transactional receive. Không sửa lib/tests. Chạy toàn suite.”
- **Đổi gì:** state từng peer, initial DH, root/chain/message key, AES-GCM, DH ratchet và gov copy.
- **Verify:** `python win_test_runner.py`.
- **Kết quả:** 18 tests pass trong 1.017s; `v2-full-tests.txt`. Tests 17–18 có nhãn extra credit; test 18 cover delayed msg qua DH ratchet. Test 17 thực tế deliver theo thứ tự.
- **Đánh giá → bước tiếp:** test cơ bản pass; cần audit riêng từng field header, ciphertext và replay.
- **Git:** `v2-double-ratchet`, commit `f018c95`.

## V3 — Security checks (không đổi code)
- **Prompt/câu hỏi:** “Sửa từng field header/ciphertext trong bản sao message. Có bị reject không, state giữ nguyên không, packet gốc còn nhận được không? Thử replay và 100 tin.”
- **Verify:** `python tamper_experiment.py`.
- **Kết quả:** sửa `ratchet_pub`, `receiver_iv`, `v_gov`, `c_gov`, `iv_gov`, `n`, `pn` đều reject; packet gốc kế tiếp decrypt được. Ciphertext sửa và replay reject. Sau 100 message in-order: `skipped=0`, state giữ 10 field. Output đầy đủ: `final-header-mutations.txt`.
- **Đánh giá:** không tái hiện lỗi trong các ca thử, nên không đổi code chỉ để tăng version. Đây không phải crypto audit độc lập.
- **Git:** `v3-security-evidence`, commit `7c79cb1`.

## V4 — Answers

- Chạy `src/question_6_code.py` một lần; output `question6-benchmark.txt`.
- Tạo `Answers.pdf`. Cần tự review câu trả lời và điền tên/mã thật vào `Members.txt`.

## Giới hạn test

Máy chạy Python 3.12.6, trong khi handout khuyên 3.13. Trên Windows, decorator timeout của test dùng SIGALRM nên `win_test_runner.py` bỏ timeout wrapper; assertions và crypto code không đổi, nhưng timeout enforcement không được kiểm tra. Chạy cuối cùng: `Ran 18 tests in 0.985s — OK`, xem `final-test-console.txt`.
