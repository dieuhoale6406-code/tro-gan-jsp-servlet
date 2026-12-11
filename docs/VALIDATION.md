# Kết quả kiểm tra

Ngày xác minh: **11/12/2026**, môi trường Windows, JDK Temurin 25 biên dịch đích Java 17. Kết quả phản ánh bản source được bàn giao, không thay thế việc chạy lại trên máy bảo vệ.

## Mã nguồn và JSP

- `mvn package`: build thành công `target/tro-gan.war`.
- **10 tests, 0 failures, 0 errors, 0 skipped**: JUnit + Tomcat embedded 10.1.63 + Jasper + H2 2.3.232 ở chế độ MySQL.
- Đã kiểm tra bộ lọc, phân trang, chi tiết; đăng ký, email trùng, đăng nhập, đăng xuất; CSRF, user vào admin, giả mạo role; CRUD phòng, quyền chủ tin, validation; phê duyệt và ẩn / từ chối; lưu phòng; khóa / đổi quyền có hiệu lực ở request tiếp theo; hash và SQL injection; escape nội dung HTML.
- Đã phát hiện và sửa lỗi UTF-8 của JSP include, cùng lỗi nạp JDBC driver khi WAR chạy qua classloader riêng của Tomcat.
- **GitHub Actions trên Ubuntu / Temurin Java 17: SUCCESS**, chạy `mvn --batch-mode clean verify` và upload WAR. [Lượt kiểm tra 48764727253](https://github.com/dieuhoale6406-code/tro-gan-jsp-servlet/actions/runs/48764727253), source commit `4054272`. Sau khi đổi mặc định XAMPP, `mvn package` và 10 kiểm thử tích hợp đã được chạy lại local, tất cả đạt.

## SQL và triển khai WAR

- Import file nộp `database/tro_gan.sql` thành công trên **MariaDB 10.4.32** bằng instance riêng, không tác động database học tập có sẵn.
- Tạo đủ `users`, `districts`, `rooms`, `favorites`; 3 tài khoản mẫu, 6 khu vực, 9 tin (8 được duyệt, 1 chờ duyệt).
- WAR chạy trên **Tomcat 10.1.61** cài local, dùng MySQL Connector/J 9.2.0 kết nối MariaDB.
- MySQL 8.0 chưa được chạy riêng trong môi trường này; SQL được viết cho MySQL 8.0+/MariaDB 10.4+. Bản nộp có SQL và hướng dẫn cấu hình JDBC tương ứng.
- Cấu hình mặc định đã đổi sang XAMPP local: `localhost:3306/tro_gan`, user `root`, mật khẩu trống. Đã chạy kiểm tra kết nối thật bằng `Database.open()` với MariaDB 10.4.32 ở cổng 3306, không đặt `DB_URL`, `DB_USER`, `DB_PASSWORD` hoặc `DB_DRIVER`; đọc được 9 tin mẫu. Database kiểm tra dùng thư mục riêng và đã dừng sau khi xác minh.

## Trình duyệt và giao diện

- Playwright điều khiển Edge headless, desktop **1440 × 1050** và mobile **390 × 844**.
- Luồng đi qua giao diện: tìm kiếm → chi tiết; đăng nhập user → tạo tin PENDING → xác nhận xóa → đăng xuất; đăng nhập admin → trang tin và tài khoản.
- Kết quả: **PASS**, không có JavaScript page error; trang tìm phòng và form tin không tràn ngang ở kích thước mobile đã kiểm tra.
- Đã xem ảnh chụp trang chủ desktop/mobile, chi tiết, form mobile và quản trị; font tiêu đề dùng Times New Roman để hiển thị tiếng Việt đầy đủ.

## Tài liệu

- DOCX đã được làm lại theo mẫu báo cáo môn Công nghệ Web do nhóm cung cấp: A4, trang bìa có logo/khung, header/footer, mục lục tự động và danh mục hình. Render bằng Microsoft Word sang PDF nội bộ để kiểm tra từng trang.
- Báo cáo có 32 trang, 18 hình (sơ đồ ERD/MVC và ảnh giao diện thực tế), 9 bảng; gồm lời mở đầu, phân công, giới thiệu, phân tích thiết kế, triển khai/kết quả, kiểm thử, kết luận và tài liệu tham khảo.
- Thành viên xếp theo MSSV: Võ Văn Hiếu 102240243, Lê Thị Diệu Hòa 102240244, Văn Ngọc Như Ý 102240293. Lớp học phần 24.Nh13 theo mẫu; phân công 12 điểm/người.
- Mục lục/danh mục hình được cập nhật trong Word; kiểm tra không còn tên nhóm, đề tài hoặc số liệu phim của báo cáo mẫu. File mẫu gốc không bị chỉnh sửa. PDF/ảnh render nội bộ không đưa vào repo.
- Phần cài đặt đã thống nhất với mặc định XAMPP: import SQL qua phpMyAdmin, dùng root không mật khẩu và không cần thiết lập biến môi trường. Bản render vẫn 32 trang; 31 trang không sửa có hình ảnh trùng khớp từng pixel với bản đã kiểm tra, trang cài đặt được xem lại riêng.

## Giới hạn đã ghi rõ

- Dữ liệu, số điện thoại và địa chỉ demo giả lập; sơ đồ phòng không phải ảnh thật. Không có tải ảnh, chat, thanh toán hoặc bản đồ.
- Giảm thử mật khẩu hiện theo session; triển khai production cần thêm giới hạn theo IP/tài khoản và HTTPS. Không lưu mật khẩu DB thật trong Git.
- Các PR draft phục vụ đọc diff theo người; chạy bản đầy đủ ở main. Phân công là kế hoạch trách nhiệm 1/3, nhóm xác nhận đóng góp thực tế trước khi nộp.
