# Bài tập: Publisher–Subscriber

**Môn:** Kiến trúc phần mềm

**Họ tên:** ........................ **MSSV:** ................

Chương trình viết bằng Python (thư viện pika), dùng RabbitMQ chạy trong Docker. Cách chạy xem ở [README.md](README.md).

| Chương trình | Vai trò | Queue |
|---|---|---|
| [dang_ky.py](dang_ky.py) | Publisher, gửi vào exchange fanout `dang-ky` | |
| [email_sv.py](email_sv.py) | Subscriber Email | `q.email` |
| [hoc_phi.py](hoc_phi.py) | Subscriber Học phí, 500.000đ/tín chỉ | `q.hoc_phi` |
| [thoi_khoa_bieu.py](thoi_khoa_bieu.py) | Subscriber Thời khóa biểu | `q.tkb` |
| [thong_ke.py](thong_ke.py) | Subscriber Thống kê sĩ số (câu 4) | `q.thong_ke` |

## Câu 1. Đăng ký 1 môn: Email, Học phí, Thời khóa biểu có đều nhận được thông báo không?

**Có, cả ba đều nhận được.** Đăng ký chỉ gửi một lần vào exchange kiểu fanout. Exchange chép thông báo vào mọi queue đang gắn với nó, mà mỗi chương trình có một queue riêng nên mỗi chương trình nhận được một bản.

Trong ảnh, SV01 đăng ký môn INT3105 lúc 21:29:15 và cả ba chương trình cùng xử lý ngay lúc đó.

![Câu 1: cả ba chương trình đều nhận thông báo](minh_chung/answer1.png)

## Câu 2. Nếu cả 3 chương trình cùng đọc một hàng đợi thì chuyện gì xảy ra? Vì sao?

**Mỗi thông báo chỉ đến được một trong ba chương trình.** Trong ảnh, cả ba cùng đọc `q.chung`, và 6 môn đăng ký bị chia ra:

| Chương trình | Số thông báo | Môn nhận được |
|---|---|---|
| Email | 4 | INT3105, INT2208, INT1008, ELT2035 |
| Học phí | 1 | MAT1101 |
| Thời khóa biểu | 1 | PHY1100 |

Hậu quả là sinh viên thiếu email, học phí bị tính thiếu và thời khóa biểu thiếu môn.

**Vì sao:** queue chỉ giữ một bản của mỗi thông báo, giao cho đúng một chương trình và xóa đi khi chương trình đó ack. Ba chương trình trở thành các consumer tranh nhau việc (competing consumers), không còn là Pub/Sub. Chương trình nào xử lý nhanh hơn thì được giao nhiều hơn, nên số lượng chia không đều.

![Câu 2: sáu thông báo bị chia cho ba chương trình](minh_chung/answer2.png)

## Câu 3. Tắt Học phí, đăng ký 5 môn rồi bật lại: Học phí có nhận đủ 5 không? Nếu mất thì sửa thế nào?

**Tùy loại queue: queue tạm thì mất cả 5, queue bền (durable) thì nhận đủ 5.**

### Trước khi sửa: dùng queue tạm, mất cả 5

Khi Học phí tắt (19:09:14), queue tạm của nó bị xóa theo. Lúc đăng ký 5 môn (19:09:21), exchange không còn queue nào của Học phí để chép vào. Khi bật lại (19:09:29), Học phí được cấp một queue mới, trống, nên không nhận được gì.

Đăng ký gửi 5 thông báo:

![Câu 3: đăng ký 5 môn](minh_chung/answer3_3.png)

Email vẫn đang bật nên nhận đủ 5:

![Câu 3: Email nhận đủ 5](minh_chung/answer3_1.png)

Học phí bật lại nhưng không nhận được thông báo nào:

![Câu 3: Học phí bị mất thông báo](minh_chung/answer3_2.png)

### Cách sửa

1. **Queue durable, có tên cố định** (`q.hoc_phi`): queue vẫn còn và giữ thông báo trong lúc Học phí tắt.
2. **Message persistent:** thông báo được ghi xuống đĩa, không mất khi RabbitMQ khởi động lại.
3. **Ack thủ công:** xử lý xong mới ack; nếu tắt giữa chừng thì RabbitMQ giao lại.

Học phí phải chạy ít nhất một lần trước đó để queue được tạo và gắn vào exchange.

### Sau khi sửa: nhận đủ 5

Học phí tắt lúc 19:30:03, sau đó 5 môn được đăng ký trong lúc Học phí đang tắt. Queue `q.hoc_phi` vẫn còn nên giữ lại 5 thông báo. Bật lại lúc 19:30:21, Học phí nhận đủ 5, tổng 7.500.000đ.

![Câu 3: sau khi sửa, Học phí nhận đủ 5](minh_chung/answer3_7.png)

## Câu 4. Muốn thêm chương trình Thống kê sĩ số từng môn, có phải sửa chương trình Đăng ký không?

**Không.** Chỉ cần viết thêm [thong_ke.py](thong_ke.py), tạo queue riêng `q.thong_ke` và gắn vào exchange `dang-ky`. Đăng ký chỉ biết exchange chứ không biết ai nhận, nên thêm bao nhiêu subscriber cũng không phải sửa.

Lưu ý: Thống kê chỉ nhận được các thông báo gửi sau khi queue của nó đã gắn vào exchange.

Đăng ký cho SV01 (2 môn) và SV02 (1 môn):

![Câu 4: đăng ký](minh_chung/answer4_3.png)

Thống kê đếm đúng: INT3105 có 2 sinh viên, MAT1101 có 1 sinh viên:

![Câu 4: Thống kê sĩ số](minh_chung/answer4_2.png)

Email vẫn hoạt động bình thường:

![Câu 4: Email vẫn nhận bình thường](minh_chung/answer4_1.png)

## Câu 5. Một thông báo bị gửi 2 lần: học phí có bị cộng 2 lần không? Sửa thế nào?

**Có, nếu không xử lý.** RabbitMQ không biết hai thông báo là một, nên Học phí cứ nhận là cộng.

### Trước khi sửa: bị cộng 2 lần

Đăng ký môn INT3105 rồi gửi lại chính thông báo đó:

![Câu 5: đăng ký rồi gửi lại](minh_chung/answer5_2.png)

Môn 3 tín chỉ giá 1.500.000đ bị tính thành 3.000.000đ:

![Câu 5: học phí bị cộng 2 lần](minh_chung/answer5_1.png)

### Cách sửa

Làm cho Học phí **idempotent**, tức là nhận trùng vẫn ra một kết quả. Mỗi thông báo có một mã riêng. Trước khi cộng tiền, Học phí lưu mã đó vào bảng `da_xu_ly` (khóa chính); nếu mã đã có thì bỏ qua. Lưu mã và cộng tiền nằm trong cùng một transaction, nên không có trường hợp chỉ làm được một nửa.

### Sau khi sửa: chỉ cộng 1 lần

Lần gửi lại bị nhận ra là trùng và bỏ qua, tổng vẫn là 1.500.000đ:

![Câu 5: bỏ qua thông báo trùng](minh_chung/answer5_3.png)
