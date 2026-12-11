# Phân công và hướng dẫn review

Mỗi người phụ trách **12 điểm công việc, tương đương 1/3 khối lượng dự kiến**. Điểm thể hiện độ phức tạp và trách nhiệm kiểm tra, không tính bằng số dòng mã. Đây là kế hoạch để nhóm tiếp nhận, review, chỉnh sửa và trình bày mã nguồn đã chuẩn bị; chỉ ghi nhận đóng góp thực tế sau khi mỗi người làm và xác nhận.

| Thành viên | Phần chính | 4 điểm nghiệp vụ | 4 điểm xử lý / dữ liệu | 4 điểm giao diện / kiểm tra |
|---|---|---|---|---|
| Võ Văn Hiếu — 102240243 | Tài khoản và phân quyền | Đăng ký, đăng nhập, đăng xuất | UserDao, hash mật khẩu, session, CSRF, kiểm tra quyền | Form tài khoản, test quyền và đăng nhập, hướng dẫn cài đặt |
| Lê Thị Diệu Hòa — 102240244 | Tìm kiếm và xem phòng | Bộ lọc, sắp xếp, phân trang, chi tiết | Search, truy vấn danh mục, chỉ mục tìm kiếm | Trang chủ, thẻ phòng, responsive, test tìm kiếm / XSS |
| Văn Ngọc Như Ý — 102240293 | Tin đăng và quản trị | CRUD tin, duyệt / ẩn / từ chối, lưu phòng | RoomService, kiểm tra chủ sở hữu, giao dịch quyền admin | Trang quản lý / form tin, SQL mẫu, test CRUD và quản trị |

## Lê Thị Diệu Hòa

- Đọc `model/Search.java`, `web/CatalogServlet.java`, `WEB-INF/views/{home,detail,cards}.jsp*`, `assets/style.css`, `assets/room.svg`.
- Trong `RoomDao.java`, tập trung `where`, `search`, `count`, `find`, `isPublic`, `districts`; đọc chỉ mục `idx_room_catalog` trong SQL.
- Chạy ca `catalogFiltersPaginationAndJspRendering` và `passwordHashAndSqlInjection`; phối hợp Hiếu ở kiểm tra hash và Như Ý ở escape nội dung phòng.
- Tự thử: kết hợp khu vực + khoảng giá + diện tích, sắp giá, sang trang giữ bộ lọc, từ khóa tiếng Việt, không có kết quả, giá âm, min > max, mở tin không công khai, dùng màn hình 390 px.
- Giải thích khi bảo vệ: cách DAO tạo điều kiện có tham số; vì sao whitelist cột sắp xếp; LIMIT/OFFSET; vì sao chỉ hiển thị tin đã duyệt.

## Võ Văn Hiếu

- Đọc `security/{Passwords,SecurityFilter}.java`, `dao/UserDao.java`, `web/{AuthServlet,Web}.java`, `config/Database.java`, `WEB-INF/web.xml` và hai JSP đăng ký / đăng nhập.
- Đọc phần validation họ tên, email, số điện thoại, mật khẩu trong `service/Validation.java`.
- Chạy các ca `roleAndCsrfGuards`, `registerValidationDuplicateAndRoleCannotBeInjected`, `passwordHashAndSqlInjection`, `logoutInvalidatesSession`.
- Tự thử: email trùng, mật khẩu ngắn / xác nhận lệch, đăng ký chèn role=ADMIN, thiếu CSRF, user mở URL admin, khóa tài khoản đang đăng nhập, hạ quyền admin ở phiên khác.
- Giải thích: Guest không lưu trong DB; session mới sau đăng nhập; PBKDF2 + salt; server kiểm tra quyền kể cả khi nút giao diện bị ẩn; bảo vệ admin cuối cùng.

## Văn Ngọc Như Ý

- Đọc `web/{AccountServlet,AdminServlet}.java`, `service/RoomService.java`, phần validation tin, `WEB-INF/views/{form,mine,admin,favorites}.jsp` và `assets/app.js`.
- Trong `RoomDao.java`, tập trung `save`, `delete`, `moderate`, `owned`, `admin`, `favorite`, `favorites`, `favoriteIds`. Phối hợp Hiếu review `UserDao.updateAccess`.
- Phụ trách rà soát `database/tro_gan.sql` (khóa ngoại, CHECK, seed) và `tools/seed.py`.
- Chạy các ca `roomCrudModerationEscapingAndOwnership`, `invalidRoomPreservesValuesAndRejectsUnknownDistrict`, `favoritesAreIdempotentAndPrivate`, `adminPagesAccountLockAndFreshRoleCheck`, `publicHiddenAndLockedOwnersAreNotVisible`.
- Tự thử: thêm → chờ duyệt → duyệt → xem công khai → sửa → chờ duyệt lại → xóa; sửa ID thành tin người khác; thông tin không hợp lệ vẫn giữ form; lưu phòng lặp; từ chối / ẩn tin; khóa / mở tài khoản.
- Giải thích: kiểm tra quyền ở service và điều kiện owner trong SQL; chuyển trạng thái; POST–redirect–GET; khóa ngoại xóa favorites theo phòng.

## Review trên GitHub

Repo: https://github.com/dieuhoale6406-code/tro-gan-jsp-servlet

| Người phụ trách | PR đọc phần thay đổi |
|---|---|
| Lê Thị Diệu Hòa | [PR #1 — Tìm kiếm, danh mục và giao diện](https://github.com/dieuhoale6406-code/tro-gan-jsp-servlet/pull/1) |
| Võ Văn Hiếu | [PR #2 — Tài khoản, session và phân quyền](https://github.com/dieuhoale6406-code/tro-gan-jsp-servlet/pull/2) |
| Văn Ngọc Như Ý | [PR #3 — CRUD tin, kiểm duyệt và SQL](https://github.com/dieuhoale6406-code/tro-gan-jsp-servlet/pull/3) |

Ba PR draft là ba **lát cắt review** cùng trỏ vào `review/base`. Shared model và cấu hình nằm ở base. Mỗi PR chỉ đưa vào các file thuộc phạm vi chính của một người; các nhánh review không chạy độc lập vì có phụ thuộc chéo. Clone / checkout **main** để chạy và test toàn bộ, dùng tab Files changed của PR để đọc đúng phần. Không merge các PR này vào main vì main đã chứa đầy đủ mã. Sau review, ghi nhận sửa đổi thật bằng nhánh mới xuất phát từ main và PR mới về main.

`RoomDao` nằm trong PR của Hòa vì là điểm vào dữ liệu danh mục; Như Ý vẫn review các phương thức ghi dữ liệu được liệt kê ở trên. `Validation` và `UserDao` nằm trong PR của Hiếu; Như Ý phối hợp rà soát validation phòng và quản lý quyền. Khối lượng được cân bằng theo phạm vi trách nhiệm 12 điểm, không theo việc file nằm ở PR nào.

Mỗi người đọc phần của mình, thử các kịch bản, để lại nhận xét cụ thể theo dòng và sửa ít nhất những vấn đề phát hiện. Review chéo: Hòa kiểm tra Như Ý; Hiếu kiểm tra Hòa; Như Ý kiểm tra Hiếu. Những phần dùng chung cần cả ba thống nhất. Không tạo commit mạo danh hai thành viên còn lại.

## Trước khi nộp

1. Cả nhóm chạy `mvn clean package`, cùng thực hiện kịch bản demo.
2. Mỗi người xác nhận lại phần việc thực tế; chỉnh tỷ lệ trong DOCX nếu khác kế hoạch.
3. Kiểm tra thông tin bìa đã được bổ sung: MSSV, lớp học phần 24.Nh13 và giảng viên theo mẫu báo cáo.
4. Nộp source, SQL và DOCX; không nộp `.m2`, `.runtime`, tài khoản cá nhân hoặc mật khẩu DB thật.
