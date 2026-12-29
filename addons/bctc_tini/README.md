# bctc_tini — Báo cáo B01-DN, B02-DN và dashboard tài chính

- Hóa đơn > Báo cáo > **Báo cáo tài chính B01, B02**: chọn kỳ, "Xem trên màn hình" hoặc "In PDF".
- Hóa đơn > Báo cáo > **Dashboard tài chính quản trị** (cũng có trong ứng dụng Báo cáo tổng quan): dùng chung cho mọi người có quyền Hóa đơn.
- Ánh xạ chỉ tiêu ↔ tài khoản ở `models/bctc_lines.py`. Cấu trúc mã số theo TT 200/2014; TT 99/2025 (hiệu lực 01/01/2026) đổi tên B01 và một số chỉ tiêu, sửa bảng này nếu cần.
- B01 tự cộng lãi lỗ chưa kết chuyển (loại 5–9) vào chỉ tiêu 421, và tự kiểm tra Tổng tài sản = Tổng nguồn vốn.

## Cài lên máy Azure (container `odoo:20`)

1. Chép thư mục `bctc_tini` lên máy chủ, ví dụ `~/tini_aichatbox_odoo/deploy/addons/bctc_tini`.
2. Trong `deploy/docker-compose.yml`, service `odoo` thêm volume: `- ./addons:/mnt/extra-addons` (ảnh `odoo` chính thức đã có `/mnt/extra-addons` trong addons path).
3. `docker compose -f deploy/docker-compose.yml up -d odoo` (Odoo khởi động lại, mất khoảng 1 phút).
4. Ứng dụng > Cập nhật danh sách ứng dụng > tìm "Báo cáo tài chính B01" > Kích hoạt.

## Test

```
odoo-bin -c odoo.conf --addons-path=...,<thư mục chứa bctc_tini> -d <db tạm> -i bctc_tini --test-enable --test-tags /bctc_tini --stop-after-init
```
