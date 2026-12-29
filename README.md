# Bánh ngon Tini: Odoo chạy bằng Docker

Dữ liệu demo của một tiệm bánh trên Odoo 20.0 Community và PostgreSQL 16. Lần chạy đầu tiên tự khôi phục database và file đính kèm từ thư mục `backup/`.

## Cần có

- Git.
- Docker Desktop (hoặc Docker Engine kèm Docker Compose v2), đang chạy.
- Khoảng 5 GB ổ đĩa trống.
- Cổng 8069 chưa bị chương trình khác dùng (đổi được, xem bên dưới).

## Chạy

```
git clone https://github.com/Yuu2006/banh-ngon-tini-odoo.git
cd banh-ngon-tini-odoo
docker compose pull
docker compose up -d
```

Phiên bản image được ghim trong `docker-compose.yml` (file dump cần PostgreSQL 16.10 trở lên, repo dùng `postgres:16.16`).

Lần đầu mất vài phút (chưa tính thời gian tải image). Sau khi lệnh chạy xong, Odoo còn cần thêm một lúc để chép file và khởi động. Mở http://localhost:8069 để đăng nhập. Xem tiến trình bằng `docker compose logs -f` (Ctrl+C để thoát).

## Module tự viết (thư mục `addons/`)

Được cài tự động khi khởi động.

- `bctc_tini`: báo cáo tài chính B01-DN, B02-DN và dashboard tài chính (Hóa đơn > Báo cáo). Xem `addons/bctc_tini/README.md`.
- `tini_sale_rules`: trần giảm giá theo danh mục hoặc sản phẩm (POS, đơn bán, web) và cập nhật giá theo hạng ngay trên web. Dữ liệu demo đặt trần **30%** cho các loại bánh. Đổi ở ô "Giảm tối đa (%)" trên danh mục web hoặc sản phẩm (mức riêng của sản phẩm ghi đè danh mục, 0 là không giới hạn).

Nếu bạn đã chạy bản cũ của repo, sau `git pull` phải làm lại từ đầu (xem "Làm lại từ đầu") thì mới có dữ liệu mới.

## Tài khoản demo

Mật khẩu chung: `BanhTini-demo-2026`

| Tài khoản | Quyền |
|---|---|
| `admin` | Quản trị hệ thống (Cài đặt) và quản trị các ứng dụng |
| `demo1` | Như `admin`, nhưng không thấy ứng dụng Tuyển dụng và Live Chat, không có quyền quản lý Nghỉ phép |
| `demo2` | Như `demo1` |
| `demo3` | Người dùng thường: Mua hàng và Điểm bán hàng (không có Cài đặt) |
| `demo4` | Quản trị hệ thống và các ứng dụng |

Dữ liệu Điểm bán hàng (POS) có sẵn **một ca đang mở**. Bạn có thể bán tiếp trong ca đó hoặc đóng ca.

Dữ liệu lấy từ máy chủ của nhóm ngày 29/12/2026. Lần khởi động đầu, Odoo chạy các tác vụ định kỳ đã quá hạn và có thể tạo thêm bản ghi, nên số đếm có thể lệch. Bánh thành phẩm có hạn sử dụng vài ngày nên nhiều lô sẽ hiện là đã hết hạn.

Đã bỏ hoặc thay trước khi công bố: tên, email, số điện thoại thật; mật khẩu và khóa API; máy chủ gửi mail (email sẽ không gửi được); lịch sử chat; số tài khoản ngân hàng (mã VietQR trong demo trỏ tới số giả `0000000000`, **đừng chuyển tiền theo mã này**).

## Đổi cổng

```
cp .env.example .env
```

Sửa `ODOO_PORT` trong file `.env` (ví dụ `8070`), chạy `docker compose up -d`, rồi mở `http://localhost:8070`.

Mẹo: nếu máy đang chạy một Odoo khác, hãy dùng cổng khác và mở `http://127.0.0.1:<cổng>`, vì cookie của `localhost` dùng chung cho mọi cổng.

## Dừng và chạy lại

```
docker compose down
docker compose up -d
```

Dữ liệu bạn đã thay đổi được giữ nguyên.

## Làm lại từ đầu

```
docker compose down -v
docker compose up -d
```

**`down -v` xóa mọi thay đổi bạn đã làm** và khôi phục lại từ `backup/`. Cũng cần làm vậy nếu muốn nạp bản `backup/` mới sau `git pull`.

## Lần chạy đầu bị lỗi

Phần này chỉ dành cho khi chưa chạy thành công lần nào. Xem trạng thái bằng `docker compose ps -a`, xem nguyên nhân bằng `docker compose logs db` và `docker compose logs odoo`.

**`odoo` báo `exited`, còn `db` báo `healthy`:** database vẫn ổn, **không cần** `down -v`. Sửa theo lỗi trong log rồi chạy `docker compose up -d`. Nếu log báo `/backup/filestore is empty`, chạy `git restore backup` trước.

**`db` báo `unhealthy` hoặc `exited`** (ví dụ bị ngắt giữa chừng): chạy lại `up` là không đủ vì database đang dở dang:

1. `docker compose down -v` (xóa dữ liệu trong Docker, gồm cả thay đổi của bạn).
2. Kiểm tra thư mục `backup/`. Nếu `dump.sql.gz` hoặc file trong `filestore/` bị thiếu, Docker có thể đã tạo một thư mục rỗng cùng tên: xóa thư mục rỗng đó rồi chạy `git restore backup`.
3. `docker compose up -d`.

## Lưu ý bảo mật

- Đây là dữ liệu demo, chỉ để chạy thử trên máy cá nhân.
- Odoo chỉ mở cổng trên máy bạn (`127.0.0.1`), database không mở cổng ra ngoài.
- Mật khẩu demo được công khai trong repo. **Không dùng nó, hoặc bộ cấu hình này, trên máy chủ truy cập được từ Internet.**
