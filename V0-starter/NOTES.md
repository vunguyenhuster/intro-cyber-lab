# V0 — Starter / chưa implement

**Prompt:** “Đọc đề, lib.py và tests. Xác định hàm còn thiếu; chạy baseline trước khi sửa.”

**Thay đổi code:** Không sửa. Đây là starter nguyên bản.

**Kiểm tra:** `python tests/test_messenger.py`.

**Kết quả:** 18 test dừng ở setup vì `generate_certificate()` còn `NotImplementedError`.

**Đánh giá:** Cần làm certificate trước, vì chưa thể bắt đầu session khi chưa có identity và verified peer certificate.
