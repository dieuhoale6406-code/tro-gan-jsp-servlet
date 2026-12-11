"""Create the submission document. Run with Codex's bundled Python/python-docx."""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Header','Footer']:
    style=doc.styles[name];style.font.name='Times New Roman';style.font.color.rgb=RGBColor(0,0,0)
    style.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
    for attr in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
        style.element.rPr.rFonts.attrib.pop(qn('w:'+attr),None)
normal=doc.styles['Normal'];normal.font.size=Pt(12)
normal.paragraph_format.line_spacing=1.1;normal.paragraph_format.space_after=Pt(6)
for name,size in [('Title',18),('Heading 1',15),('Heading 2',13)]:
    s=doc.styles[name];s.font.size=Pt(size);s.paragraph_format.keep_with_next=True
    s.paragraph_format.space_before=Pt(12 if name!='Title' else 0);s.paragraph_format.space_after=Pt(6)
for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):border.set(qn('w:val'),'nil')
doc.core_properties.title='Trọ Gần – Mô tả chức năng và phân công nhóm'
doc.core_properties.author='Nhóm Trọ Gần'
doc.core_properties.subject='Bài tập lớn JSP–Servlet theo mô hình MVC'
header=sec.header.paragraphs[0];header.text='TRỌ GẦN   —   BÀI TẬP LỚN CÔNG NGHỆ WEB'
header.runs[0].font.size=Pt(9)
footer=sec.footer.paragraphs[0];footer.alignment=2
footer.add_run('Trọ Gần — Trang ').font.size=Pt(10)
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)

def p(text,style=None):return doc.add_paragraph(text,style)
def h(text):doc.add_heading(text,1)
def page():doc.add_page_break()
def table(headers,rows,widths):
    t=doc.add_table(rows=1,cols=len(headers));t.autofit=False
    for col,width in zip(t.columns,widths):col.width=Inches(width)
    for cell,width,label in zip(t.rows[0].cells,widths,headers):cell.width=Inches(width);cell.text=label
    repeat=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for row in rows:
        cells=t.add_row().cells
        for c,w,txt in zip(cells,widths,row):c.width=Inches(w);c.text=str(txt)
    for i,row in enumerate(t.rows):
        for cell in row.cells:
            cell.vertical_alignment=0
            pr=cell._tc.get_or_add_tcPr()
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8EDE6' if i==0 else 'FFFFFF');pr.append(shade)
            borders=OxmlElement('w:tcBorders')
            for edge in ['top','left','bottom','right']:
                b=OxmlElement('w:'+edge);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'D9D9D9');borders.append(b)
            pr.append(borders)
            margin=OxmlElement('w:tcMar')
            for edge in ['top','left','bottom','right']:
                e=OxmlElement('w:'+edge);e.set(qn('w:w'),'80');e.set(qn('w:type'),'dxa');margin.append(e)
            pr.append(margin)
            for par in cell.paragraphs:
                par.paragraph_format.space_after=Pt(3);par.paragraph_format.line_spacing=1.05
                for run in par.runs:run.font.name='Times New Roman';run.font.size=Pt(11);run.bold=i==0
        cant=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(cant)
    p('') .paragraph_format.space_after=Pt(0)
    return t

doc.add_heading('TRỌ GẦN',0)
p('Mô tả chức năng và phân công nhóm', 'Subtitle')
p('Đề tài: Xây dựng website tìm kiếm nhà trọ\nHọc phần: Lập trình JSP–Servlet theo mô hình MVC\nNhóm: Lê Thị Diệu Hòa, Võ Văn Hiếu, Văn Ngọc Như Ý')
h('1. Mục tiêu và phạm vi')
p('Trọ Gần giúp người tìm thuê tra cứu phòng theo nhu cầu và liên hệ trực tiếp người đăng. Người dùng có thể đăng, chỉnh sửa, xóa tin của mình và lưu phòng yêu thích. Quản trị viên kiểm duyệt tin, quản lý trạng thái và quyền tài khoản. Website có đủ xem, chèn, cập nhật, xóa và tìm kiếm thông tin theo yêu cầu bài tập.')
p('Phạm vi triển khai: tìm kiếm nhà trọ tại các khu vực Đà Nẵng, giao diện tiếng Việt, giá thuê theo tháng. Dữ liệu và liên hệ mẫu là giả lập. Sơ đồ phòng chỉ dùng minh họa; hệ thống chưa có tải ảnh, chat, bản đồ, thanh toán hoặc gửi email.')
h('2. Công nghệ và tổ chức MVC')
table(['Lớp / thành phần','Trách nhiệm'],[
('Model, DAO và Service','Java 17; model dữ liệu; JDBC truy cập MySQL/MariaDB; service kiểm tra dữ liệu và quyền sở hữu.'),
('Controller','Servlet tiếp nhận GET/POST, gọi nghiệp vụ, đặt request attribute và chuyển đến View.'),
('View','JSP và JSTL trong WEB-INF/views; HTML/CSS đơn giản, responsive; không viết SQL trong JSP.'),
('Phân quyền và bảo vệ','SecurityFilter kiểm tra session, vai trò và CSRF; PBKDF2 lưu mật khẩu; SQL dùng PreparedStatement.'),
('Đóng gói','Maven WAR; Tomcat 10.1; Jakarta Servlet 6.0. SQL nộp trong database/tro_gan.sql.')],[1.6,4.9])
p('Luồng xử lý: trình duyệt → Filter → Servlet → Service/DAO → cơ sở dữ liệu → Servlet → JSP. Các thao tác ghi dùng POST, sau thành công chuyển hướng để tránh gửi lặp khi tải lại trang.')

page();h('3. Vai trò và quyền trong hệ thống')
table(['Chức năng','Guest','User','Admin'],[
('Tìm kiếm, lọc, sắp xếp, phân trang','Có','Có','Có'),
('Xem chi tiết tin công khai','Có','Có','Có'),
('Đăng ký / đăng nhập','Có','Đăng xuất','Đăng xuất'),
('Lưu / bỏ lưu phòng','Không','Riêng tư','Riêng tư'),
('Thêm tin nhà trọ','Không','Có','Có'),
('Sửa, xóa và xem tin chưa công khai','Không','Tin của mình','Mọi tin'),
('Duyệt, từ chối, ẩn tin','Không','Không','Có'),
('Tìm, khóa, mở, đổi quyền tài khoản','Không','Không','Có')],[3.2,0.9,1.2,1.2])
p('Guest là người chưa đăng nhập, không có tài khoản GUEST trong cơ sở dữ liệu. Tài khoản mới luôn là USER; vai trò không lấy từ dữ liệu đăng ký do trình duyệt gửi lên. Admin không được tự khóa hoặc tự hạ quyền. Hệ thống bảo vệ ít nhất một admin hoạt động bằng giao dịch và khóa bản ghi.')
h('4. Chức năng tìm kiếm và xem thông tin')
p('Trang tìm phòng cho phép lọc đồng thời theo từ khóa trong tiêu đề, địa chỉ hoặc mô tả; khu vực; khoảng giá; diện tích tối thiểu; loại phòng. Kết quả có thể sắp xếp mới nhất, giá tăng hoặc giảm, phân trang 6 tin/trang và giữ lại bộ lọc khi chuyển trang.')
p('Thẻ phòng hiển thị tiêu đề, khu vực, địa chỉ, giá, diện tích và tình trạng còn phòng. Chi tiết hiển thị mô tả, người đăng và số liên hệ. Tin đã cho thuê vẫn được xem nếu đã duyệt, có nhãn rõ ràng. Tin của tài khoản bị khóa không hiển thị công khai.')
p('Chỉ tin APPROVED thuộc người đăng đang hoạt động được đưa vào danh mục công khai. Người ngoài không mở được tin PENDING, REJECTED hoặc HIDDEN bằng cách đổi mã trong URL; chủ tin và admin được xem để quản lý.')

page();h('5. Chèn, cập nhật, xóa và quản trị')
table(['Nghiệp vụ','Đầu vào, xử lý và kết quả'],[
('Đăng ký và đăng nhập','Kiểm tra họ tên, email duy nhất, số điện thoại, mật khẩu 8–128 ký tự và xác nhận. Lưu hash PBKDF2 có salt. Đăng nhập tạo session mới; đăng xuất hủy session.'),
('Chèn tin','Người đã đăng nhập nhập tiêu đề, khu vực, loại phòng, địa chỉ, giá, diện tích, mô tả và còn phòng. Dữ liệu hợp lệ được lưu PENDING.'),
('Cập nhật tin','Chủ tin hoặc admin mở form sửa. Sau khi lưu, tin về PENDING để duyệt lại. Dữ liệu sai không ghi vào DB và form giữ nội dung đã nhập.'),
('Xóa tin','Chủ tin hoặc admin xác nhận xóa. Server kiểm tra quyền; DELETE có điều kiện chủ sở hữu. Danh sách lưu tham chiếu phòng tự xóa theo khóa ngoại.'),
('Duyệt và ẩn tin','Admin tìm theo tiêu đề / trạng thái, xem chi tiết, duyệt APPROVED, từ chối REJECTED hoặc ẩn HIDDEN. Tin được cập nhật ngay trong danh mục.'),
('Lưu phòng','User/admin lưu hoặc bỏ lưu tin công khai; danh sách riêng theo tài khoản. Lưu lặp không tạo bản ghi trùng.'),
('Quản lý tài khoản','Admin tìm theo họ tên / email; đổi USER hoặc ADMIN; khóa / mở. Quyền và trạng thái được kiểm tra lại từ DB ở từng request.')],[1.5,5.0])
h('6. Ràng buộc và xử lý lỗi')
p('Giá từ 100.000 đến 100.000.000 đồng/tháng; diện tích từ 1 đến 1.000 m²; loại phòng và khu vực phải hợp lệ. Cả server và cơ sở dữ liệu kiểm tra ràng buộc. Bộ lọc giá âm, min lớn hơn max, mã hoặc trang sai trả lỗi hợp lệ.')
p('Mọi POST có token CSRF; JSP escape nội dung người dùng để giảm XSS. Không đưa stack trace ra trang lỗi. Kiểm tra quyền phía server áp dụng cả khi người dùng tự đổi URL hoặc gửi POST ngoài giao diện.')

page();h('7. Thiết kế cơ sở dữ liệu')
table(['Bảng','Thông tin chính và quan hệ'],[
('users','id, name, email duy nhất, phone, password_hash, role, active, created_at. Một người có nhiều tin.'),
('districts','id, name duy nhất. Một khu vực có nhiều tin. Khu vực dùng cho tìm kiếm trong bài tập.'),
('rooms','owner_id → users; district_id → districts; tiêu đề, mô tả, địa chỉ, giá, diện tích, loại, tình trạng, trạng thái duyệt và ngày đăng.'),
('favorites','Khóa chính (user_id, room_id), ngày lưu. Quan hệ nhiều–nhiều giữa user và room; xóa phụ thuộc bằng ON DELETE CASCADE.')],[1.25,5.25])
p('Có chỉ mục rooms(status, district_id, price) cho bộ lọc và rooms(owner_id, id) cho tin của tôi. CHECK giới hạn role, status, loại phòng, giá và diện tích. File SQL tạo cấu trúc và dữ liệu mẫu; không DROP dữ liệu hiện có. Import vào cơ sở dữ liệu mới, không chạy lặp trên cùng bộ bảng.')
h('8. Cài đặt và tài khoản thử nghiệm')
p('Cài JDK 17+, Maven, Tomcat 10.1 và MySQL 8.0+ hoặc MariaDB 10.4+. Import database/tro_gan.sql. Tạo tài khoản DB riêng, cấp quyền SELECT/INSERT/UPDATE/DELETE. Đặt DB_URL, DB_USER, DB_PASSWORD trước khi chạy Tomcat; không ghi mật khẩu DB thật vào source.')
p('Chạy mvn clean package (hoặc build.ps1), chép target/tro-gan.war vào thư mục webapps của Tomcat rồi khởi động server. Mở http://localhost:8080/tro-gan/. Hướng dẫn từng lệnh nằm trong README.md.')
table(['Vai trò','Email mẫu','Mật khẩu mẫu'],[
('Admin','admin@trogan.local','Admin@123'),('User đăng tin','an@trogan.local','User@123'),('User tìm phòng','binh@trogan.local','User@123')],[1.4,3.2,1.9])
p('Bản nộp gồm source code Maven, database/tro_gan.sql và tài liệu Word này. Mật khẩu mẫu chỉ phục vụ local. Hệ thống không được mô tả là đã sẵn sàng triển khai production.')

page();h('9. Phân công cân bằng cho ba thành viên')
p('Mỗi thành viên được giao 12 điểm công việc, tương đương 1/3 khối lượng dự kiến. Mỗi phần gồm 4 điểm nghiệp vụ, 4 điểm xử lý dữ liệu và 4 điểm giao diện / kiểm tra. Đây là kế hoạch phụ trách tiếp nhận và review bản mã nguồn hỗ trợ chuẩn bị, không xác nhận đóng góp thực tế đã hoàn tất. Nhóm cần cập nhật sau khi từng người review, sửa và xác nhận phần việc.')
table(['Thành viên','Phạm vi phụ trách và sản phẩm bàn giao'],[
('Lê Thị Diệu Hòa\n12 điểm (1/3)','Tìm kiếm, bộ lọc, sắp xếp, phân trang, chi tiết phòng; Search, CatalogServlet, các truy vấn đọc trong RoomDao; trang chủ, thẻ phòng, CSS responsive. Kiểm thử tìm kiếm, phân trang, nội dung escape và màn hình nhỏ.'),
('Võ Văn Hiếu\n12 điểm (1/3)','Đăng ký / đăng nhập / đăng xuất; UserDao, Passwords, SecurityFilter, cấu hình session và CSRF; form tài khoản, validation tài khoản; kiểm thử phân quyền, session và hướng dẫn cài đặt.'),
('Văn Ngọc Như Ý\n12 điểm (1/3)','CRUD tin, duyệt / ẩn / từ chối, lưu phòng; AccountServlet, AdminServlet, RoomService, phương thức ghi RoomDao và ràng buộc SQL; giao diện quản lý. Kiểm thử CRUD, quyền chủ tin và quản trị.')],[1.5,5.0])
p('Phần dùng chung: cả ba thống nhất model, schema, URL, quy tắc phân quyền và luồng MVC. Như Ý phối hợp Hiếu ở validation phòng và giao dịch đổi quyền; Hòa phối hợp Như Ý ở RoomDao và điều kiện hiển thị công khai. Các việc dùng chung đã nằm trong tổng 12 điểm của từng người, không tính thêm phần trăm.')
h('10. Tổ chức review và xác nhận đóng góp')
p('Mỗi người đọc các file được liệt kê trong docs/REVIEW.md, chạy các ca phụ trách và để lại nhận xét cụ thể theo dòng. Review chéo: Hòa kiểm tra Như Ý; Hiếu kiểm tra Hòa; Như Ý kiểm tra Hiếu. Khi bảo vệ, mỗi người giải thích đường đi request qua Controller, Model/DAO và View trong phần của mình.')
p('Repo public: github.com/dieuhoale6406-code/tro-gan-jsp-servlet. Ba PR draft chia phạm vi để đọc diff riêng, dùng base review/base. Nhánh main chứa ứng dụng đầy đủ để chạy; các nhánh review không chạy độc lập. Không merge các PR review vào main vì main đã có mã; chỉnh sửa thực tế tạo nhánh mới từ main.')

page();h('11. Kế hoạch kiểm thử và nghiệm thu')
table(['Nhóm kiểm tra','Điều kiện đạt và người rà soát'],[
('Danh mục (Hòa)','Kết hợp bộ lọc trả đúng dữ liệu, sắp giá đúng, sang trang giữ bộ lọc, trạng thái rỗng rõ ràng. Tin chưa công khai không xuất hiện.'),
('Tài khoản (Hiếu)','Đăng ký hợp lệ, chặn email trùng, không tự cấp ADMIN, đăng nhập / đăng xuất đúng. CSRF sai bị chặn; user không vào admin.'),
('Tin đăng (Như Ý)','Thêm → PENDING → duyệt → công khai → sửa → PENDING → xóa. Chặn sửa / xóa tin người khác; validation giữ nội dung form.'),
('Quản trị (Như Ý, Hiếu)','Khóa tài khoản mất quyền ngay; mở và đổi quyền đúng; chặn tự khóa / tự hạ quyền. Tin của người bị khóa không công khai.'),
('Bảo vệ dữ liệu (cả nhóm)','Payload SQL injection không vượt đăng nhập; nội dung script được escape; danh sách lưu riêng tư; xóa phòng dọn favorites.'),
('Hiển thị (Hòa, cả nhóm)','JSP chạy trên Tomcat thật, tiếng Việt đúng, form có nhãn, focus bàn phím rõ và bố cục dùng được trên desktop / mobile.')],[1.7,4.8])
p('Bộ kiểm thử tự động gồm 10 ca tích hợp HTTP, khởi động Tomcat/Jasper với H2 chế độ MySQL trong bộ nhớ; chạy bằng mvn test. Các ca bao phủ đăng ký, vai trò, CSRF, CRUD, moderation, favorites, khóa tài khoản, session, hash và SQL injection. H2 dùng cho kiểm thử, không thay thế cơ sở dữ liệu nộp MySQL/MariaDB.')
p('Kết quả chạy và phạm vi xác minh thực tế được ghi riêng trong docs/VALIDATION.md để nhóm dễ cập nhật. Trước khi nộp, cả ba chạy lại build và demo trên máy trình bày, không chỉ dựa vào kết quả kiểm thử tự động.')
h('12. Hồ sơ nộp và việc nhóm cần xác nhận')
p('Nộp source code, file SQL và DOCX. Không đóng gói cache Maven, database runtime, log hoặc mật khẩu cá nhân. Mỗi người xác nhận đóng góp thực tế và cập nhật nếu tỷ lệ khác kế hoạch; bổ sung MSSV, lớp và giảng viên nếu môn học yêu cầu. Các thông tin này chưa được cung cấp nên tài liệu không tự điền.')
p('Kịch bản trình bày: Hòa demo tìm kiếm và xem phòng; Hiếu demo tài khoản / phân quyền; Như Ý demo CRUD / kiểm duyệt. Chi tiết ở docs/DEMO.md. Tham chiếu kỹ thuật: tài liệu tương thích Tomcat 10.1 tại https://tomcat.apache.org/migration-10.1.html.')

out=ROOT/'docs/TroGan_MoTaChucNang_PhanCong.docx'
doc.save(out)
print(out)
