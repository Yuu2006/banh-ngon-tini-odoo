# Bánh ngon Tini: Odoo chạy bằng Docker

Dữ liệu demo của một tiệm bánh trên Odoo 20.0 Community và PostgreSQL 16. Lần chạy đầu tiên tự khôi phục database và file đính kèm từ thư mục `backup/`.

## Cần có

- Git.
- Docker Desktop (hoặc Docker Engine kèm Docker Compose v2), đang chạy.
- Khoảng 5 GB ổ đĩa trống.
- Cổng 8069 chưa bị chương trình khác dùng (đổi được, xem bên dưới).

## Chạy

Thay `<URL-repo>` bằng địa chỉ của repo này:

```
git clone <URL-repo> tini
cd tini
docker compose pull
docker compose up -d
```

Đừng bỏ qua `docker compose pull`: file dump cần PostgreSQL 16.10 trở lên, image `postgres:16` cũ có sẵn trên máy sẽ làm khôi phục lỗi.

Lần đầu mất vài phút (chưa tính thời gian tải image). Sau khi lệnh chạy xong, Odoo còn cần thêm một lúc để chép file và khởi động. Mở http://localhost:8069 để đăng nhập. Xem tiến trình bằng `docker compose logs -f` (Ctrl+C để thoát).

## Tài khoản demo

Mật khẩu chung: `BanhTini-demo-2026`

| Tài khoản | Quyền |
|---|---|
| `admin` | Quản trị hệ thống (Cài đặt) và quản trị các ứng dụng |
| `demo1` | Quản trị hệ thống (Cài đặt) và quản trị các ứng dụng |
| `demo2` | Quản trị hệ thống (Cài đặt) và quản trị các ứng dụng |
| `demo3` | Người dùng thường: Mua hàng và Điểm bán hàng (không có Cài đặt) |

Dữ liệu Điểm bán hàng (POS) có sẵn **một ca đang mở**. Bạn có thể bán tiếp trong ca đó hoặc đóng ca.

## Đổi cổng

```
cp .env.example .env
```

Sửa `ODOO_PORT` trong file `.env` (ví dụ `8070`), chạy `docker compose up -d`, rồi mở `http://localhost:8070`.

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

Nếu lần chạy đầu bị lỗi hoặc bị ngắt giữa chừng (ví dụ `db` báo `unhealthy` hoặc `exited`), chạy lại `up` là không đủ vì database đang dở dang:

1. `docker compose down -v` (xóa dữ liệu trong Docker, gồm cả thay đổi của bạn).
2. Kiểm tra thư mục `backup/`. Nếu `dump.sql.gz` hoặc file trong `filestore/` bị thiếu, Docker có thể đã tạo một thư mục rỗng cùng tên: xóa thư mục rỗng đó rồi chạy `git restore backup`.
3. `docker compose pull`, sau đó `docker compose up -d`.

Xem nguyên nhân bằng `docker compose logs db` và `docker compose logs odoo`.

## Lưu ý bảo mật

- Đây là dữ liệu demo, chỉ để chạy thử trên máy cá nhân.
- Odoo chỉ mở cổng trên máy bạn (`127.0.0.1`), database không mở cổng ra ngoài.
- Mật khẩu demo được công khai trong repo. **Không dùng nó, hoặc bộ cấu hình này, trên máy chủ truy cập được từ Internet.**
