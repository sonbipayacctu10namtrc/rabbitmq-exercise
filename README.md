# Thông báo đăng ký môn - Publisher/Subscriber với RabbitMQ

| File | Vai trò |
|---|---|
| `dang_ky.py` | Publisher: gửi thông báo, gửi lại thông báo cũ |
| `email_sv.py` | Subscriber Email |
| `hoc_phi.py` | Subscriber Học phí (500.000đ/tín chỉ) |
| `thoi_khoa_bieu.py` | Subscriber Thời khóa biểu |
| `thong_ke.py` | Subscriber Thống kê sĩ số (câu 4) |
| `chung.py` | Kết nối RabbitMQ dùng chung |
| [BAI_LAM.md](BAI_LAM.md) | **Bài trả lời 5 câu hỏi, kèm ảnh** |
| `minh_chung/` | Ảnh chụp kết quả |

## Cách chạy

```bash
docker compose up -d          # Web UI: http://localhost:15672 (guest / guest)
python3 -m venv .venv
source .venv/bin/activate     # làm ở mỗi terminal
pip install -r requirements.txt
```

Mở 4 terminal:

```bash
python email_sv.py
python hoc_phi.py
python thoi_khoa_bieu.py
python dang_ky.py SV01 INT3105:3
```

`python dang_ky.py --gui-lai` gửi lại thông báo cuối. `./lam_sach.sh` xóa queue và dữ liệu cũ.

## Làm lại từng câu

Tắt các chương trình và chạy `./lam_sach.sh` trước mỗi câu.

- **Câu 2:** chạy 3 subscriber với `--hang-doi q.chung`, rồi đăng ký 6 môn.
- **Câu 3:** bật `hoc_phi.py --tam` (bị mất) hoặc `hoc_phi.py` (không mất), Ctrl+C, đăng ký 5 môn, bật lại.
- **Câu 4:** bật thêm `thong_ke.py`.
- **Câu 5:** `hoc_phi.py --khong-chong-trung` (lỗi) so với `hoc_phi.py`, rồi `dang_ky.py --gui-lai`.
