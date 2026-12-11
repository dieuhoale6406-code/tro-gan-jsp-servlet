# Trọ Gần

Website tìm kiếm nhà trọ tại Đà Nẵng, bài tập lớn **JSP–Servlet theo MVC**.

Lớp học phần: **24.Nh13**. Thành viên theo thứ tự MSSV: **Võ Văn Hiếu — 102240243**, **Lê Thị Diệu Hòa — 102240244**, **Văn Ngọc Như Ý — 102240293**.

## Chạy chương trình

Yêu cầu: JDK 17+, Maven 3.9+, Tomcat **10.1.x**, MySQL 8.0+ hoặc MariaDB 10.4+. Dự án dùng `jakarta.servlet`, không chạy trực tiếp trên Tomcat 9 (`javax.servlet`).

1. Tạo cơ sở dữ liệu bằng `database/tro_gan.sql`, import một lần vào máy local có MySQL/MariaDB. File tạo database `tro_gan`; không xóa dữ liệu hiện có. Ví dụ trong MySQL CLI:

   ```sql
   SOURCE D:/DUT/KY1NAM3/CNW/TroGan/database/tro_gan.sql;
   CREATE USER 'trogan'@'localhost' IDENTIFIED BY 'ThayBangMatKhauCuaBan';
   GRANT SELECT, INSERT, UPDATE, DELETE ON tro_gan.* TO 'trogan'@'localhost';
   ```

2. Đặt biến môi trường trước khi khởi động Tomcat, trong cùng cửa sổ PowerShell:

   ```powershell
   $env:DB_URL='jdbc:mysql://localhost:3306/tro_gan?useUnicode=true&characterEncoding=UTF-8&serverTimezone=Asia/Ho_Chi_Minh'
   $env:DB_USER='trogan'
   $env:DB_PASSWORD='ThayBangMatKhauCuaBan'
   mvn clean package
   Copy-Item target/tro-gan.war C:/apache-tomcat-10.1.61/webapps/
   & C:/apache-tomcat-10.1.61/bin/catalina.bat run
   ```

   Hoặc dùng `./build.ps1` nếu Maven của NetBeans đã được cài. Nếu Tomcat đang chạy, dừng và khởi động lại để nhận biến môi trường; không chạy hai server cùng cổng. Đường dẫn Tomcat trong ví dụ cần đổi theo máy.

3. Truy cập **http://localhost:8080/tro-gan/**. NetBeans/Eclipse có thể import `pom.xml` như Maven Web Application.

## Tài khoản dữ liệu mẫu

| Vai trò | Email | Mật khẩu |
|---|---|---|
| Admin | admin@trogan.local | Admin@123 |
| User, người đăng | an@trogan.local | User@123 |
| User, người tìm | binh@trogan.local | User@123 |

Các tài khoản, số điện thoại, địa chỉ và tin đăng trong SQL là **dữ liệu giả lập** cho bài tập. Chỉ dùng tài khoản mẫu trên máy thực hành. Cơ sở dữ liệu thật cần đổi mật khẩu và xóa dữ liệu demo.

## Chức năng

| Chức năng | Guest | User | Admin |
|---|---|---|---|
| Tìm phòng theo từ khóa, khu vực, giá, diện tích, loại phòng | Có | Có | Có |
| Sắp xếp, phân trang, xem chi tiết tin đã duyệt | Có | Có | Có |
| Đăng ký / đăng nhập | Có | Đăng xuất | Đăng xuất |
| Lưu / bỏ lưu phòng | — | Danh sách riêng | Danh sách riêng |
| Chèn, sửa, xóa tin | — | Tin của mình | Mọi tin |
| Xem tin chờ duyệt, bị ẩn, từ chối | — | Tin của mình | Mọi tin |
| Duyệt / từ chối / ẩn tin; tìm kiếm quản trị | — | — | Có |
| Tìm tài khoản; khóa / mở; đổi USER / ADMIN | — | — | Có |

Tin mới hoặc vừa sửa luôn về `PENDING`. Chỉ tin `APPROVED` thuộc tài khoản đang hoạt động mới hiện công khai. Tin đã cho thuê vẫn có thể xem, được ghi rõ “Đã cho thuê”. Admin không thể tự khóa / hạ quyền; giao dịch bảo vệ admin hoạt động cuối cùng. `GUEST` là trạng thái chưa đăng nhập, không phải bản ghi tài khoản.

Không có thanh toán, bản đồ trực tuyến, chat, tải ảnh hoặc gửi email. Sơ đồ phòng là SVG minh họa, không phải ảnh phòng thật. Khu vực là nhóm tìm kiếm quen dùng trong bài tập, không dùng làm danh mục đơn vị hành chính pháp lý.

## Kiến trúc

```text
HTTP → SecurityFilter → Servlet (Controller) → Service / Validation
                                               ↓
JSP + JSTL (View) ← request attributes ← DAO → JDBC → MySQL/MariaDB
```

- `model`: dữ liệu người dùng, phòng, khu vực, điều kiện tìm kiếm.
- `dao`: SQL có tham số; không nhúng SQL trong JSP.
- `service`: xác thực dữ liệu, quyền sở hữu tin.
- `web`: xử lý HTTP và chuyển hướng sau khi ghi dữ liệu.
- `security`: PBKDF2, session và CSRF. Quyền được đọc mới từ DB trên mỗi request.
- `WEB-INF/views`: JSP, không truy cập trực tiếp bằng URL.
- `database/tro_gan.sql`: cấu trúc, ràng buộc, chỉ mục và dữ liệu mẫu.

Không tự nhận đây là sản phẩm production: cơ chế giảm thử mật khẩu hiện theo session; cần giới hạn theo IP/tài khoản và HTTPS nếu triển khai công khai. Gói này phục vụ chạy local và chấm bài.

## Kiểm thử và review

```powershell
mvn test
```

10 ca kiểm thử tích hợp khởi động Tomcat/Jasper thật trên cổng ngẫu nhiên, dùng H2 chế độ MySQL trong bộ nhớ và chạy qua HTTP. Không cần hoặc tác động đến MySQL của bạn. Bộ SQL cũng được kiểm tra riêng trên MariaDB 10.4.

Xem [phân công và phạm vi review](docs/REVIEW.md), [kịch bản demo](docs/DEMO.md), [kết quả kiểm tra](docs/VALIDATION.md) và [skill đã chọn](docs/SKILLS.md). Bản mô tả để nộp: `docs/TroGan_MoTaChucNang_PhanCong.docx`.

Các PR dùng để review theo phạm vi được tạo với base riêng `review/base`; bản chạy hoàn chỉnh ở nhánh **main**. Đây là bản mã nguồn khởi đầu được hỗ trợ tạo bằng công cụ; phân công 1/3 là kế hoạch phụ trách và review, không xác nhận phần việc thực tế đã hoàn thành của từng người.

Tham chiếu tương thích: [Tomcat 10.1 và Jakarta Servlet 6.0](https://tomcat.apache.org/migration-10.1.html).
