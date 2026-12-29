# Bánh ngon Tini: Odoo chạy bằng Docker

Dữ liệu demo của một tiệm bánh trên Odoo 20.0 Community và PostgreSQL 16. Bạn chỉ cần Git và Docker, không phải cài Odoo hay PostgreSQL. Lần chạy đầu tiên tự khôi phục database, file đính kèm và cài hai module tự viết.

## Cài đặt

### Bước 1. Cài Git và Docker

Máy có rồi thì bỏ qua bước này. Cần khoảng 5 GB ổ đĩa trống.

**Windows** (chạy trong PowerShell):

```
winget install --id Git.Git -e
winget install --id Docker.DockerDesktop -e
```

Cài xong, khởi động lại máy nếu được yêu cầu. Nếu Docker Desktop báo thiếu WSL, mở PowerShell bằng quyền Administrator, chạy `wsl --install` rồi khởi động lại máy.

**macOS:** cài [Docker Desktop](https://www.docker.com/products/docker-desktop/) và Git (`xcode-select --install`).

**Linux:** cài [Docker Engine](https://docs.docker.com/engine/install/) kèm plugin Compose, và Git.

Mở Docker Desktop, đợi nó chạy xong, rồi kiểm tra bằng cửa sổ terminal mới:

```
git --version
docker compose version
docker info
```

Cả ba lệnh phải chạy không báo lỗi.

### Bước 2. Tải repo

```
git clone https://github.com/Yuu2006/banh-ngon-tini-odoo.git
cd banh-ngon-tini-odoo
```

Mọi lệnh `docker compose` bên dưới đều chạy trong thư mục này.

### Bước 3. Đổi cổng (chỉ khi cổng 8069 đã bị chiếm)

Ví dụ máy đang chạy một Odoo khác:

```
cp .env.example .env
```

Mở file `.env`, đổi thành `ODOO_PORT=8070`. Sau đó dùng `http://127.0.0.1:8070` thay cho địa chỉ ở bước 5 (dùng `127.0.0.1` để cookie không lẫn với Odoo đang chạy ở `localhost`).

### Bước 4. Khởi động

```
docker compose up -d
```

Lần đầu Docker tải image rồi nạp database, mất vài phút tùy mạng và máy. Xem tiến trình:

```
docker compose logs -f odoo
```

Khi thấy dòng `Modules loaded.` là xong. Nhấn Ctrl+C để thoát phần xem log (Odoo vẫn chạy).

### Bước 5. Đăng nhập

Mở http://localhost:8069, tên đăng nhập `admin`, mật khẩu `BanhTini-demo-2026`.

## Tài khoản demo

Mật khẩu chung: `BanhTini-demo-2026`

| Tài khoản | Quyền |
|---|---|
| `admin` | Quản trị hệ thống (Cài đặt) và quản trị các ứng dụng |
| `demo1` | Như `admin`, nhưng không thấy ứng dụng Tuyển dụng và Live Chat, không có quyền quản lý Nghỉ phép |
| `demo2` | Như `demo1` |
| `demo3` | Người dùng thường: Mua hàng và Điểm bán hàng (không có Cài đặt) |
| `demo4` | Quản trị hệ thống và các ứng dụng |

## Sử dụng hằng ngày

| Việc | Lệnh |
|---|---|
| Xem trạng thái | `docker compose ps` |
| Tắt | `docker compose down` |
| Bật lại | `docker compose up -d` |

`down` không làm mất dữ liệu bạn đã thay đổi.

## Cập nhật khi repo có bản mới

```
git pull
docker compose down -v
docker compose up -d
```

**`down -v` xóa mọi thay đổi bạn đã làm trong Odoo** và khôi phục lại từ `backup/`. Không có `-v` thì dữ liệu mới trong `backup/` không được nạp.

Muốn làm lại từ đầu cũng dùng hai lệnh `docker compose down -v` và `docker compose up -d`.

## Khi bị lỗi

Xem trạng thái bằng `docker compose ps -a`, xem nguyên nhân bằng `docker compose logs db` và `docker compose logs odoo`.

| Hiện tượng | Cách xử lý |
|---|---|
| Báo không kết nối được Docker (`failed to connect to the docker API`) | Mở Docker Desktop, đợi chạy xong rồi thử lại |
| `port is already allocated` | Đổi cổng ở bước 3 |
| `odoo` báo `exited`, `db` báo `healthy` | Database vẫn ổn, **không cần** `down -v`. Sửa theo lỗi trong log rồi `docker compose up -d`. Nếu log báo `/backup/filestore is empty`, chạy `git restore backup` trước |
| `db` báo `unhealthy` hoặc `exited` **ở lần chạy đầu** | Database đang dở dang, làm theo 3 bước bên dưới |

Khi database dở dang ở lần chạy đầu:

1. `docker compose down -v`
2. Kiểm tra thư mục `backup/`. Nếu `dump.sql.gz` hoặc file trong `filestore/` bị thiếu, Docker có thể đã tạo một thư mục rỗng cùng tên: xóa thư mục rỗng đó rồi chạy `git restore backup`.
3. `docker compose up -d`

Nếu `db` lỗi **sau khi đã chạy được** và bạn muốn giữ dữ liệu, đừng dùng `down -v`.

## Trong repo có gì

| Đường dẫn | Nội dung |
|---|---|
| `docker-compose.yml` | Odoo và PostgreSQL, phiên bản image được ghim (file dump cần PostgreSQL 16.10 trở lên) |
| `backup/` | Database và file đính kèm |
| `addons/bctc_tini` | Báo cáo tài chính B01-DN, B02-DN và dashboard tài chính (Hóa đơn > Báo cáo). Xem `addons/bctc_tini/README.md` |
| `addons/tini_sale_rules` | Trần giảm giá (POS, đơn bán, web) và cập nhật giá theo hạng ngay trên web |

Trần giảm giá trong dữ liệu demo là **30%** cho các loại bánh. Đổi ở ô "Giảm tối đa (%)" trên danh mục web hoặc sản phẩm (mức riêng của sản phẩm ghi đè danh mục, 0 là không giới hạn).

## Về dữ liệu demo

- Lấy từ máy chủ của nhóm ngày 29/12/2026. Lần khởi động đầu, Odoo chạy các tác vụ định kỳ đã quá hạn nên số đếm có thể lệch đôi chút.
- Điểm bán hàng (POS) có sẵn **một ca đang mở**, bạn có thể bán tiếp hoặc đóng ca.
- Bánh thành phẩm có hạn sử dụng vài ngày nên nhiều lô sẽ hiện là đã hết hạn.
- Đã bỏ hoặc thay trước khi công bố: tên, email, số điện thoại thật; mật khẩu và khóa API; máy chủ gửi mail (email sẽ không gửi được); lịch sử chat; số tài khoản ngân hàng. Mã VietQR trong demo trỏ tới số giả `0000000000`, **đừng chuyển tiền theo mã này**.

## Lưu ý bảo mật

- Đây là dữ liệu demo, chỉ để chạy thử trên máy cá nhân.
- Odoo chỉ mở cổng trên máy bạn (`127.0.0.1`), database không mở cổng ra ngoài.
- Mật khẩu demo được công khai trong repo. **Không dùng nó, hoặc bộ cấu hình này, trên máy chủ truy cập được từ Internet.**
