# Kịch bản demo 8–10 phút

1. **Hòa, khoảng 3 phút:** mở trang chủ ở vai trò guest; lọc Liên Chiểu, giá 2,2–2,5 triệu; xem diện tích, mô tả, số liên hệ. Xóa bộ lọc, sắp giá, sang trang 2; trình bày Servlet → DAO → JSP.
2. **Hiếu, khoảng 3 phút:** đăng ký một user; thử email trùng; đăng nhập và giải thích session / PBKDF2. Dùng user truy cập `/admin/users` để thấy 403; thử guest mở `/account/new` sẽ về đăng nhập. Giải thích CSRF và SQL có tham số.
3. **Như Ý, khoảng 3 phút:** user đăng tin và xem “Chờ duyệt”; admin duyệt; guest xem được tin. User sửa tin → chờ duyệt lại; admin từ chối hoặc ẩn; user xóa tin. Lưu / bỏ lưu phòng; admin khóa và mở tài khoản.

Không bấm liên hệ vì số điện thoại mẫu không phải liên hệ cho thuê thật. Xem lại các thông tin mặc định của dữ liệu demo trước khi trình bày.

## Các URL cần biết

| URL trong `/tro-gan` | Vai trò |
|---|---|
| `/rooms`, `/room?id=1` | Guest, user, admin |
| `/register`, `/login` | Guest |
| `/account/rooms`, `/account/new`, `/account/edit?id=1` | User / admin, có kiểm tra quyền sở hữu |
| `/account/favorites` | User / admin |
| `/admin/rooms`, `/admin/users` | Admin |

Mọi thao tác thay đổi dữ liệu dùng POST với CSRF. GET `/logout` trả 405; đăng xuất bằng nút trong giao diện.
