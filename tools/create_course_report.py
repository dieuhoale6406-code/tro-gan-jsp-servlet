"""Adapt the user-provided course-report DOCX by patching its original OOXML.

Usage: python tools/create_course_report.py --template reference.docx --assets .runtime/report-assets
The reference is read-only. Microsoft Word must refresh TOCs after generation.
"""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from copy import deepcopy
from lxml import etree as E
from PIL import Image
import argparse,hashlib,json,re,sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--template',required=True);ap.add_argument('--assets',required=True)
ap.add_argument('--output',default=str(ROOT/'docs/TroGan_MoTaChucNang_PhanCong.docx'))
args=ap.parse_args();src=Path(args.template);assets=Path(args.assets);out=Path(args.output)
assert src.resolve()!=out.resolve()
expected='c5e04a215abf54829e66e57f781a6c427c7ae7641ef9acb01dd36232078fe0bf'
assert hashlib.sha256(src.read_bytes()).hexdigest()==expected,'Reference changed; inspect it again before adapting.'
with ZipFile(src) as z: parts={i.filename:z.read(i.filename) for i in z.infolist()}
n={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','wp':'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','pic':'http://schemas.openxmlformats.org/drawingml/2006/picture'}
def q(name):prefix,local=name.split(':');return '{'+n[prefix]+'}'+local
root=E.fromstring(parts['word/document.xml']);body=root.find(q('w:body'));ps=body.findall(q('w:p'));tables=body.findall(q('w:tbl'))
def prop(p,tag,attrs):
    pp=p.find(q('w:pPr'))
    if pp is None:pp=E.Element(q('w:pPr'));p.insert(0,pp)
    el=pp.find(q(tag))
    if el is None:el=E.SubElement(pp,q(tag))
    for k,v in attrs.items():el.set(q('w:'+k),str(v))
    return el
def setp(p,text):
    """Keep every source run's rPr, put the replacement into the first text run."""
    runs=p.xpath('.//w:r[w:t]',namespaces=n)
    first=runs[0] if runs else E.SubElement(p,q('w:r'))
    for node in p.xpath('.//w:t|.//w:tab|.//w:br',namespaces=n):node.getparent().remove(node)
    for chunk in re.split('(\n|\t)',text):
        if chunk=='\n':E.SubElement(first,q('w:br'))
        elif chunk=='\t':E.SubElement(first,q('w:tab'))
        elif chunk:
            t=E.SubElement(first,q('w:t'));t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');t.text=chunk
    return p
def strip_marks(el):
    for x in el.xpath('.//w:bookmarkStart|.//w:bookmarkEnd',namespaces=n):x.getparent().remove(x)
    for x in el.iter():
        for k in list(x.attrib):
            if E.QName(k).localname in ['paraId','textId']:del x.attrib[k]
    return el
def clone(p,text):return setp(strip_marks(deepcopy(p)),text)
def before(anchor,nodes):
    for node in nodes:anchor.addprevious(node)
def no_break(p):
    pp=p.find(q('w:pPr'))
    if pp is not None:
        for x in pp.findall(q('w:pageBreakBefore')):pp.remove(x)
def plain(p):
    pp=p.find(q('w:pPr'))
    if pp is not None:
        for tag in ['w:numPr','w:tabs']:
            for x in pp.findall(q(tag)):pp.remove(x)
    prop(p,'w:ind',{'left':0,'right':0,'firstLine':0,'hanging':0})
def cell_text(cell,text):
    pars=cell.findall(q('w:p'));prototype=deepcopy(pars[-1]);lines=text.split('\n')
    for i,line in enumerate(lines):
        if i>=len(pars):cell.append(deepcopy(prototype));pars=cell.findall(q('w:p'))
        setp(pars[i],line)
    for p in pars[len(lines):]:cell.remove(p)
def filltable(table,rows):
    old=table.findall(q('w:tr'));prototype=deepcopy(old[1])
    while len(old)<len(rows):table.append(deepcopy(prototype));old=table.findall(q('w:tr'))
    for row in old[len(rows):]:table.remove(row)
    for i,(row,values) in enumerate(zip(table.findall(q('w:tr')),rows)):
        for cell,text in zip(row.findall(q('w:tc')),values):cell_text(cell,text)
        trpr=row.find(q('w:trPr'))
        if trpr is None:trpr=E.SubElement(row,q('w:trPr'))
        for h in trpr.findall(q('w:trHeight')):trpr.remove(h)
        E.SubElement(trpr,q('w:cantSplit'))
        if i==0 and trpr.find(q('w:tblHeader')) is None:E.SubElement(trpr,q('w:tblHeader'))

texts={
15:'TÌM KIẾM NHÀ TRỌ',
20:'\t\t\tVõ Văn Hiếu – MSSV: 102240243',21:'\t\t\tLê Thị Diệu Hòa – MSSV: 102240244',22:'\t\t\tVăn Ngọc Như Ý – MSSV: 102240293',
28:'Nhu cầu tìm nhà trọ của sinh viên và người đi làm tại Đà Nẵng thường gắn với nhiều điều kiện như khu vực, giá thuê, diện tích và tình trạng phòng. Thông tin được đăng ở nhiều nơi khiến người tìm thuê mất thời gian tổng hợp, trong khi người cho thuê cần một kênh trình bày và cập nhật tin rõ ràng.',
29:'Từ nhu cầu đó, đề tài “Xây dựng website tìm kiếm nhà trọ Trọ Gần” được thực hiện trong học phần Công nghệ Web. Website tập trung vào tra cứu phòng theo nhu cầu, xem thông tin và liên hệ người đăng; đồng thời cung cấp chức năng đăng tin, quản lý tin của người dùng và kiểm duyệt nội dung của quản trị viên.',
30:'Báo cáo trình bày yêu cầu, thiết kế cơ sở dữ liệu, tổ chức chương trình theo mô hình MVC, các chức năng đã cài đặt và kết quả chạy thử. Việc phân công được chia thành ba phạm vi chuyên môn có khối lượng tương đương; mỗi thành viên phụ trách đọc hiểu, rà soát và kiểm tra phần việc của mình trước khi tích hợp và trình bày sản phẩm.',
37:'Nhiệm vụ được phân chia theo ba nhóm chức năng, mỗi thành viên phụ trách 12 điểm công việc, tương đương 1/3 khối lượng dự kiến. Điểm công việc phản ánh nghiệp vụ, xử lý dữ liệu và kiểm tra giao diện; không tính theo số dòng mã.',
40:'Trọ Gần là website tìm kiếm và quản lý thông tin nhà trọ tại Đà Nẵng. Mỗi tin gồm tiêu đề, khu vực, địa chỉ, giá theo tháng, diện tích, loại phòng, mô tả, tình trạng còn phòng và liên hệ người đăng. Người tìm thuê tra cứu tin đã duyệt; người đăng tự quản lý tin; admin kiểm duyệt và quản lý tài khoản.',
42:'Mục tiêu của đề tài là xây dựng một ứng dụng web dễ sử dụng, có dữ liệu tập trung và phân quyền Guest, User, Admin rõ ràng. Website đáp ứng các thao tác xem, chèn, cập nhật, xóa và tìm kiếm thông tin theo yêu cầu môn học, với các chức năng chính sau:',
43:'Thiết kế trang tìm phòng, thẻ thông tin và trang chi tiết phòng rõ ràng, dùng được trên máy tính và điện thoại.',
44:'Hỗ trợ tìm kiếm kết hợp từ khóa, khu vực, khoảng giá, diện tích tối thiểu, loại phòng; sắp xếp và phân trang.',
45:'Cho phép người dùng lưu hoặc bỏ lưu phòng theo tài khoản và liên hệ trực tiếp người đăng qua số điện thoại.',
46:'Cung cấp thêm, sửa, xóa tin thuộc quyền quản lý; tin mới hoặc vừa sửa được chuyển về trạng thái chờ duyệt.',
47:'Xây dựng đăng ký, đăng nhập, đăng xuất; admin duyệt, từ chối, ẩn tin và khóa, mở hoặc đổi quyền tài khoản.',
48:'Áp dụng MVC, truy vấn SQL có tham số và kiểm tra quyền ở máy chủ để tổ chức mã nguồn và bảo vệ dữ liệu.',
50:'Các bước thực hiện gồm xác định yêu cầu, thiết kế dữ liệu và luồng xử lý, xây dựng giao diện JSP/JSTL, cài đặt Servlet và lớp nghiệp vụ, sau đó tích hợp với cơ sở dữ liệu qua JDBC. Dự án dùng Maven để quản lý thư viện và đóng gói WAR.',
51:'Chương trình được chạy thử với MariaDB trên Tomcat; các luồng quan trọng được kiểm tra qua HTTP bằng JUnit và qua trình duyệt Edge. Cấu trúc báo cáo, các sơ đồ và ảnh kết quả được đối chiếu với mã nguồn hiện có để bảo đảm mô tả đúng chức năng.',
56:'Hệ thống có ba đối tượng: Guest là khách chưa đăng nhập; User là tài khoản thông thường; Admin là quản trị viên. Guest không phải một bản ghi trong bảng users. Quyền sử dụng được kiểm tra trên server theo bảng dưới đây.',
58:'Khách đăng ký bằng họ tên, email, số điện thoại, mật khẩu và xác nhận mật khẩu. Server kiểm tra email duy nhất, số điện thoại hợp lệ và mật khẩu dài 8–128 ký tự. Mật khẩu được lưu bằng PBKDF2WithHmacSHA256 với salt riêng; tài khoản mới luôn có quyền USER.',
59:'Đăng nhập thành công tạo session mới để giảm nguy cơ cố định phiên; đăng xuất hủy session. SecurityFilter đọc lại vai trò và trạng thái từ cơ sở dữ liệu ở mỗi request, kiểm tra CSRF cho POST và chặn người không có quyền truy cập các URL quản lý.',
60:'Tìm kiếm và lọc phòng',
61:'CatalogServlet nhận điều kiện từ lớp Search. RoomDao ghép các điều kiện SQL có tham số theo từ khóa, khu vực, giá, diện tích và loại phòng; các lựa chọn sắp xếp nằm trong danh sách cho phép. Kết quả phân trang 6 tin/trang, giữ bộ lọc khi chuyển trang. Chỉ tin APPROVED của tài khoản đang hoạt động được hiển thị công khai.',
62:'Xem chi tiết và lưu phòng',
63:'Trang chi tiết hiển thị mô tả, địa chỉ, giá, diện tích, trạng thái và số liên hệ người đăng. User hoặc admin có thể lưu, bỏ lưu phòng. Danh sách lưu riêng theo tài khoản, không mất khi đăng xuất và không có bản ghi trùng nhờ khóa chính ghép.',
64:'Thêm, sửa và xóa tin đăng',
65:'User quản lý tin của mình; admin quản lý mọi tin. RoomService kiểm tra chủ sở hữu trước khi sửa, còn câu lệnh UPDATE/DELETE tiếp tục giới hạn owner_id khi người thao tác không phải admin. Form được xác thực ở server; lưu thành công chuyển hướng về danh sách. Tin thêm mới hoặc vừa sửa luôn về PENDING để được duyệt lại.',
68:'Cơ sở dữ liệu tro_gan có bốn bảng: districts, rooms, users và favorites. Dữ liệu mẫu gồm 6 khu vực, 3 tài khoản, 9 tin (8 tin đã duyệt, 1 tin chờ duyệt) và 1 lượt lưu. Bộ ký tự utf8mb4 phục vụ nội dung tiếng Việt; các liên hệ và tin mẫu chỉ dùng cho thực hành.',
71:'Một khu vực có nhiều tin; một người dùng có nhiều tin đăng. Bảng favorites tạo quan hệ nhiều–nhiều giữa users và rooms, với khóa chính (user_id, room_id). Khi xóa phòng, các lượt lưu liên quan tự xóa theo ON DELETE CASCADE. Khóa ngoại của rooms tiếp tục giữ tính hợp lệ của người đăng và khu vực [3].',
73:'Bảng districts',74:'Bảng rooms',75:'Bảng users',77:'Bảng favorites',
81:'Chương trình áp dụng MVC với các lớp model, service và DAO. Servlet tiếp nhận HTTP và điều hướng; service kiểm tra dữ liệu và quyền sở hữu; DAO truy cập cơ sở dữ liệu qua JDBC. Model mang dữ liệu đến JSP/JSTL để hiển thị. SecurityFilter xử lý đăng nhập, vai trò và CSRF trước khi yêu cầu đến Servlet.',
85:'SQL chỉ nằm trong DAO; JSP sử dụng EL/JSTL và c:out để hiển thị nội dung đã escape. Các thành phần header, footer và thẻ phòng được tách thành fragment. Những thao tác thay đổi dữ liệu dùng POST cùng CSRF; đường dẫn Servlet được khai báo trong web.xml. PreparedStatement dùng các vị trí tham số thay cho nối trực tiếp dữ liệu đầu vào [1].',
87:'Dự án là Maven Web Application. Java nằm trong src/main/java/vn/trogan; JSP và tài nguyên tĩnh nằm trong src/main/webapp. File SQL, tài liệu và kiểm thử được tách riêng. Cấu trúc các thư mục chính như sau:',88:'TroGan/',
127:'Yêu cầu cài đặt gồm JDK 17 trở lên, Maven 3.9, Tomcat 10.1 và XAMPP có MariaDB 10.4 trở lên. XAMPP cung cấp database và phpMyAdmin; ứng dụng JSP–Servlet chạy trên Tomcat. Dự án dùng jakarta.servlet và được triển khai với Tomcat 10.1 [2].',
128:'Các bước cài đặt và chạy chương trình:',
129:'Bước 1: Bật Apache và MySQL trong XAMPP Control Panel. Mở http://localhost/phpmyadmin/, chọn Import và nhập database/tro_gan.sql. File tự tạo database tro_gan, bốn bảng và dữ liệu mẫu; nếu đã import thành công thì bỏ qua bước nhập lại.',
130:'Bước 2: Sử dụng cấu hình mặc định đã có trong Database.java: máy chủ localhost, cổng 3306, database tro_gan, tài khoản root và mật khẩu trống. Không cần tạo user DB riêng hoặc đặt biến môi trường khi dùng XAMPP với cấu hình này.',
131:'Bước 3: Mở thư mục dự án, chạy mvn clean package hoặc build.ps1. Chép target/tro-gan.war vào thư mục webapps của Tomcat.',
132:'Bước 4: Khởi động Tomcat và mở URL bên dưới. Nếu Tomcat đang chạy, dừng trước khi thay WAR rồi khởi động lại. Nếu XAMPP dùng cổng hoặc mật khẩu khác mặc định, sửa thông tin trong Database.java và build lại.',
134:'http://localhost:8080/tro-gan/',
135:'Tài khoản mẫu: admin@trogan.local / Admin@123 (admin); an@trogan.local / User@123 (người đăng); binh@trogan.local / User@123 (người tìm). Đây là dữ liệu thử nghiệm, không dùng cho hệ thống vận hành thực tế.',
137:'Các hình sau được chụp trực tiếp từ bản WAR chạy trên Tomcat và MariaDB. Ảnh minh họa các trạng thái và thao tác chính, không phải bản thiết kế giả lập.',
139:'Trang chủ đưa công cụ tìm phòng lên vị trí dễ tiếp cận. Khách có thể tra cứu ngay; thanh điều hướng cung cấp đăng nhập và tạo tài khoản. Màu nền sáng, chữ rõ và các trường lọc có nhãn giúp giao diện dễ sử dụng.',
142:'Danh sách phòng trọ',143:'Kết quả trình bày dưới dạng thẻ, mỗi trang tối đa 6 tin. Thẻ cho biết giá thuê theo tháng, diện tích, khu vực và tình trạng còn phòng. Sơ đồ phòng được ghi rõ là hình minh họa, không phải ảnh phòng thực tế.',
146:'Tìm kiếm và lọc phòng',147:'Ví dụ chọn Liên Chiểu, giá từ 2.200.000 đến 2.500.000 đồng/tháng: hệ thống trả về phòng có gác gần Đại học Bách khoa. Người xem có thể thay đổi điều kiện hoặc xóa bộ lọc để trở lại danh sách đầy đủ.',
150:'Xem chi tiết phòng',151:'Trang chi tiết hiển thị tiêu đề, giá, địa chỉ, diện tích, tình trạng và mô tả phòng. Khối liên hệ người đăng nằm bên cạnh; khách chưa đăng nhập có đường dẫn đăng nhập để lưu phòng.',
155:'Form đăng ký gồm họ tên, email, số điện thoại, mật khẩu và xác nhận. Thông tin không hợp lệ được báo lỗi; đăng ký thành công chuyển đến trang đăng nhập. Vai trò USER được đặt tại server, không nhận từ form.',
159:'User đăng nhập thành công về danh mục phòng; admin về trang quản lý tin. Thanh điều hướng sau đăng nhập có Đã lưu, Tin của tôi, Đăng tin và Đăng xuất. Hình dưới sử dụng tài khoản mẫu của người tìm phòng.',
164:'Danh sách phòng đã lưu',165:'Người dùng lưu hoặc bỏ lưu từ trang chi tiết. Trang Đã lưu chỉ hiển thị các tin đã duyệt còn được phép công khai và thuộc danh sách riêng của tài khoản. Khóa chính ghép ngăn thao tác lưu lặp tạo thêm bản ghi.',
171:'Khi tài khoản USER nhập trực tiếp URL /admin/rooms, máy chủ trả HTTP 403. Kiểm tra ở SecurityFilter vẫn có hiệu lực dù người dùng tự gửi yêu cầu ngoài các nút được hiển thị trên giao diện.',
174:'Quản lý và duyệt tin',175:'Admin xem, tìm theo tiêu đề hoặc trạng thái, mở chi tiết và chọn Duyệt, Từ chối hoặc Ẩn. Các nút Sửa và Xóa dùng chung quy trình quản lý tin. Bản chụp có tin vừa được tạo để kiểm tra luồng chờ duyệt.',
178:'Thêm tin nhà trọ',179:'User hoặc admin điền tiêu đề, khu vực, loại phòng, địa chỉ, giá, diện tích, mô tả và tình trạng còn phòng. Sau khi lưu, tin về PENDING; người đăng xem được trong Tin của tôi, còn guest chưa xem được trước khi admin duyệt.',
183:'Cập nhật thông tin tin đăng',184:'Form sửa lấy thông tin hiện có của tin thuộc quyền quản lý. Người dùng chỉnh sửa và gửi lại; server kiểm tra giá, diện tích, khu vực và chủ sở hữu. Mọi lần sửa thành công đưa tin về PENDING, kể cả tin trước đó đã được duyệt.',
188:'Xóa tin đăng',189:'Trong Tin của tôi, nút Xóa yêu cầu xác nhận bằng hộp thoại của trình duyệt. Sau xác nhận, server kiểm tra CSRF và quyền quản lý trước khi DELETE; các favorites tham chiếu phòng được xóa theo khóa ngoại. Hình dưới là danh sách nơi bắt đầu thao tác.',
193:'Bộ 10 kiểm thử tích hợp đã chạy thành công, không có lỗi hoặc ca bỏ qua. Ngoài H2 chế độ MySQL dùng trong kiểm thử, SQL đã được nhập trên MariaDB và các luồng giao diện được chạy bằng Edge. GitHub Actions trên Ubuntu/Java 17 cũng hoàn tất mvn clean verify và tạo WAR [6].',
196:'Hoàn thành các thao tác xem, chèn, cập nhật, xóa và tìm kiếm nhà trọ với phân quyền Guest, User, Admin.',
197:'Tổ chức mã nguồn theo MVC, tách Servlet, model, service, DAO và JSP để hỗ trợ đọc hiểu, kiểm tra và bảo trì.',
198:'Thiết kế dữ liệu có khóa chính, khóa ngoại, UNIQUE, CHECK và chỉ mục phù hợp các truy vấn danh mục và tin của tôi.',
199:'Cài đặt đăng ký, đăng nhập, đăng xuất, lưu phòng, kiểm duyệt tin và quản lý trạng thái/quyền tài khoản; có kiểm tra CSRF, session và chủ sở hữu.',
201:'Chưa hỗ trợ tải ảnh phòng lên hệ thống; các tin dùng sơ đồ minh họa. Dữ liệu mẫu chưa phản ánh đầy đủ thị trường cho thuê thực tế.',
202:'Chưa có bản đồ, chỉ đường, nhắn tin, đặt lịch xem phòng, thanh toán hoặc đánh giá người đăng.',
203:'Chưa hỗ trợ cập nhật hồ sơ và khôi phục mật khẩu qua giao diện; chưa xác minh email hoặc số điện thoại.',
204:'Cơ chế giảm thử mật khẩu hiện theo session. Nếu đưa vào vận hành, cần bổ sung giới hạn theo IP/tài khoản và triển khai HTTPS.',
205:'Kiểm thử đã xác nhận các luồng chính; chưa thực hiện đo tải đồng thời hoặc đánh giá vận hành dài hạn.',
207:'Hướng phát triển ưu tiên là thêm quản lý ảnh, cập nhật tài khoản, xác minh liên hệ và bổ sung bộ lọc tiện ích. Những phần này cần cập nhật schema và quy tắc kiểm duyệt tương ứng.',
208:'Sau đó có thể tích hợp bản đồ, đặt lịch xem phòng, báo cáo tin sai và thông báo kết quả duyệt. Việc mở rộng cần giữ kiểm tra quyền ở server và có kiểm thử cho các luồng dữ liệu mới.'}
for i,text in texts.items():setp(ps[i],text)
setp(ps[16],'TRỌ GẦN');prop(ps[16],'w:jc',{'val':'center'})
for r in ps[16].xpath('.//w:r',namespaces=n):
    rp=r.find(q('w:rPr'))
    if rp is None:rp=E.SubElement(r,q('w:rPr'))
    E.SubElement(rp,q('w:b'));E.SubElement(rp,q('w:sz')).set(q('w:val'),'28')
# Keep cover label/name emphasis from its original runs.
for t in ps[17].xpath('.//w:t',namespaces=n):t.text=(t.text or '').replace('Ths.','ThS.')
for t in ps[18].xpath('.//w:t',namespaces=n):t.text=(t.text or '').replace('Nhóm:','Lớp học phần:')

filltable(tables[0],[['STT','Thành viên','Nội dung công việc'],
 ['1','Võ Văn Hiếu\nMSSV: 102240243','Tài khoản và phân quyền (12 điểm)\nĐăng ký, đăng nhập, đăng xuất; PBKDF2, session, CSRF; validation tài khoản và kiểm thử quyền.'],
 ['2','Lê Thị Diệu Hòa\nMSSV: 102240244','Tìm kiếm và xem phòng (12 điểm)\nBộ lọc, sắp xếp, phân trang, chi tiết; truy vấn danh mục, giao diện responsive và kiểm thử tìm kiếm.'],
 ['3','Văn Ngọc Như Ý\nMSSV: 102240293','Tin đăng và quản trị (12 điểm)\nCRUD, quyền chủ tin, kiểm duyệt, lưu phòng; SQL, giao diện quản lý và kiểm thử nghiệp vụ.'],
 ['–','Cả nhóm','Công việc phối hợp\nThống nhất model, schema và URL; tích hợp, review chéo, chạy lại kiểm thử và hoàn thiện báo cáo.']])
filltable(tables[1],[['Thành phần','Công nghệ','Vai trò trong hệ thống'],
 ['Ngôn ngữ','Java 17 trở lên','Servlet, Filter, model và nghiệp vụ.'],['Giao diện','JSP, JSTL 3.0, EL; HTML, CSS, JavaScript','Hiển thị và tương tác biểu mẫu [4].'],['Cơ sở dữ liệu','MySQL 8.0+ / MariaDB 10.4+','Lưu người dùng, khu vực, tin và lượt lưu.'],['Kết nối','JDBC, MySQL Connector/J 9.2.0','PreparedStatement; truy vấn có tham số [1].'],['Máy chủ','Apache Tomcat 10.1','Jakarta Servlet 6.0 và JSP 3.1 [2].'],['Đóng gói','Maven, WAR','Quản lý phụ thuộc và build ứng dụng.'],['Bảo vệ yêu cầu','HttpSession, Filter, CSRF, PBKDF2','Đăng nhập, vai trò và mật khẩu.'],['Kiểm thử / quản lý mã','JUnit 5, H2, Playwright, GitHub Actions','Kiểm thử HTTP, trình duyệt và CI Java 17 [5][6].']])
filltable(tables[2],[['Chức năng','Guest','User','Admin'],['Xem danh mục và chi tiết tin công khai','Có','Có','Có'],['Tìm kiếm, lọc, sắp xếp, phân trang','Có','Có','Có'],['Đăng ký, đăng nhập','Có','—','—'],['Đăng xuất; lưu / bỏ lưu phòng','—','Có','Có'],['Thêm tin đăng','—','Có','Có'],['Sửa, xóa, xem tin chưa công khai','—','Tin của mình','Mọi tin'],['Duyệt / từ chối / ẩn tin','—','—','Có'],['Tìm, khóa, mở, đổi quyền tài khoản','—','—','Có']])
filltable(tables[3],[['Tên trường','Kiểu dữ liệu / ràng buộc','Ý nghĩa'],['id','BIGINT, PK, AUTO_INCREMENT','Mã khu vực'],['name','VARCHAR(80), UNIQUE, NOT NULL','Tên khu vực tìm kiếm']])
filltable(tables[4],[['Tên trường','Kiểu dữ liệu / ràng buộc','Ý nghĩa'],['id','BIGINT, PK, AUTO_INCREMENT','Mã tin'],['owner_id','BIGINT, FK, NOT NULL','Người đăng, tham chiếu users.id'],['district_id','BIGINT, FK, NOT NULL','Khu vực, tham chiếu districts.id'],['title','VARCHAR(150), NOT NULL','Tiêu đề tin'],['description','TEXT, NOT NULL','Mô tả phòng và chi phí'],['address','VARCHAR(255), NOT NULL','Địa chỉ cụ thể'],['price','DECIMAL(12,2), NOT NULL','Giá thuê/tháng, 100.000–100.000.000 đ'],['area','DECIMAL(7,2), NOT NULL','Diện tích 1–1.000 m²'],['type','VARCHAR(30), NOT NULL','Phòng trọ, Căn hộ mini hoặc Ở ghép'],['available','BOOLEAN, DEFAULT TRUE','Còn phòng hay đã cho thuê'],['status',"VARCHAR(12), DEFAULT 'PENDING'",'PENDING, APPROVED, REJECTED, HIDDEN'],['created_at','TIMESTAMP, CURRENT_TIMESTAMP','Thời điểm tạo tin']])
users_table=deepcopy(tables[4]);tables[5].getparent().replace(tables[5],users_table);tables[5]=users_table
filltable(tables[5],[['Tên trường','Kiểu dữ liệu / ràng buộc','Ý nghĩa'],['id','BIGINT, PK, AUTO_INCREMENT','Mã tài khoản'],['name','VARCHAR(80), NOT NULL','Họ tên'],['email','VARCHAR(150), UNIQUE, NOT NULL','Email đăng nhập'],['phone','VARCHAR(11), NOT NULL','Số điện thoại liên hệ'],['password_hash','VARCHAR(255), NOT NULL','Hash PBKDF2 kèm salt'],['role',"VARCHAR(10), DEFAULT 'USER'",'USER hoặc ADMIN'],['active','BOOLEAN, DEFAULT TRUE','Trạng thái hoạt động'],['created_at','TIMESTAMP, CURRENT_TIMESTAMP','Thời điểm đăng ký']])
filltable(tables[6],[['Tên trường','Kiểu dữ liệu / ràng buộc','Ý nghĩa'],['user_id','BIGINT, PK, FK, NOT NULL','Tham chiếu users.id'],['room_id','BIGINT, PK, FK, NOT NULL','Tham chiếu rooms.id'],['created_at','TIMESTAMP, CURRENT_TIMESTAMP','Thời điểm lưu phòng']])
filltable(tables[7],[['Package / thư mục','File tiêu biểu','Vai trò'],['model','Room, User, District, Search','Mô hình dữ liệu và điều kiện tìm kiếm.'],['dao / config','RoomDao, UserDao, Database','Kết nối JDBC và truy vấn SQL.'],['web','AuthServlet, CatalogServlet, AccountServlet, AdminServlet','Nhận HTTP, gọi xử lý và điều hướng.'],['service / security','RoomService, Validation, SecurityFilter, Passwords','Nghiệp vụ, kiểm tra dữ liệu và quyền.'],['WEB-INF/views','home, detail, login, form, mine, admin và fragments','Hiển thị JSP/JSTL.'],['assets','style.css, app.js, room.svg','Định dạng và tương tác giao diện.']])

code=['├── src/','│   ├── main/','│   │   ├── java/vn/trogan/','│   │   │   ├── config/Database.java','│   │   │   ├── model/','│   │   │   │   ├── User.java, Room.java','│   │   │   │   └── District.java, Search.java','│   │   │   ├── dao/','│   │   │   │   └── UserDao.java, RoomDao.java','│   │   │   ├── service/','│   │   │   │   └── Validation.java, RoomService.java','│   │   │   ├── security/','│   │   │   │   └── Passwords.java, SecurityFilter.java','│   │   │   └── web/','│   │   │       ├── AuthServlet.java, CatalogServlet.java','│   │   │       └── AccountServlet.java, AdminServlet.java, Web.java','│   │   └── webapp/','│   │       ├── index.jsp','│   │       ├── assets/','│   │       │   └── style.css, app.js, room.svg','│   │       └── WEB-INF/','│   │           ├── web.xml','│   │           └── views/','│   │               ├── home.jsp, detail.jsp','│   │               ├── login.jsp, register.jsp','│   │               ├── form.jsp, mine.jsp, favorites.jsp','│   │               ├── admin.jsp, error.jsp','│   │               └── header.jspf, footer.jspf, cards.jspf','│   └── test/java/vn/trogan/','│       └── ApplicationTest.java, TestServer.java','├── database/tro_gan.sql','├── docs/ (báo cáo, review, demo, kết quả kiểm thử)','├── tools/ (tiện ích và skills tham khảo)','├── pom.xml','├── build.ps1','└── README.md']
controls=root.xpath('//w:sdt[w:sdtPr/w:tag]',namespaces=n);assert len(controls)==36
for s,text in zip(controls,code):
    setp(s,text)

# Add functionality that is specific to rental advertisements, using source heading/body patterns.
before(ps[66],[clone(ps[57],'Kiểm duyệt tin và quản lý tài khoản'),clone(ps[58],"Admin chuyển tin sang APPROVED, REJECTED hoặc HIDDEN. Tin của tài khoản bị khóa không hiển thị công khai. Quản lý tài khoản hỗ trợ tìm theo họ tên/email, đổi USER/ADMIN và khóa/mở; không cho admin tự khóa hoặc tự hạ quyền. Giao dịch và khóa bản ghi bảo vệ admin hoạt động cuối cùng.")])
no_break(ps[66])
before(ps[79],[clone(ps[71],"Các ràng buộc CHECK giới hạn vai trò, trạng thái, loại phòng, giá và diện tích. Chỉ mục rooms(status, district_id, price) phục vụ bộ lọc; rooms(owner_id, id) hỗ trợ tin của tôi. Dữ liệu đầu vào được kiểm tra ở server trước khi ghi, kết hợp khóa ngoại và UNIQUE ở DB để giữ tính nhất quán.")])

captions={70:'Sơ đồ quan hệ cơ sở dữ liệu Trọ Gần',83:'Kiến trúc MVC và luồng xử lý yêu cầu',141:'Trang chủ Trọ Gần ở vai trò Guest',145:'Danh sách phòng và các thông tin trên thẻ',149:'Lọc theo khu vực Liên Chiểu và khoảng giá',153:'Chi tiết phòng và thông tin liên hệ',157:'Biểu mẫu đăng ký tài khoản',161:'Biểu mẫu đăng nhập',163:'Thanh điều hướng sau khi đăng nhập',167:'Trang chi tiết khi phòng đã được lưu',169:'Danh sách phòng đã lưu theo tài khoản',173:'User bị chặn khi truy cập trang admin',177:'Danh sách quản lý tin của admin',182:'Biểu mẫu thêm tin nhà trọ',187:'Biểu mẫu cập nhật thông tin tin đăng',191:'Danh sách tin và thao tác xóa'}
def caption(p,text,index):
    setp(p,f'Hình {index}. {text}');plain(p);prop(p,'w:jc',{'val':'center'});prop(p,'w:spacing',{'before':100,'after':160,'line':312,'lineRule':'auto'});prop(p,'w:keepNext',{'val':0})
for number,(idx,text) in enumerate(captions.items(),1):caption(ps[idx],text,number)

rels=E.fromstring(parts['word/_rels/document.xml.rels']);rm={x.get('Id'):x.get('Target') for x in rels}
asset_map={'image3.png':'erd','image17.png':'mvc','image13.png':'home','image19.png':'catalog','image12.png':'filter','image16.png':'detail','image8.png':'register','image7.png':'login','image15.png':'after-login','image11.png':'saved-detail','image14.png':'favorites','image2.png':'denied','image9.png':'admin','image18.png':'create-top','image4.png':'create-bottom','image1.png':'edit-top','image6.png':'edit-bottom','image5.png':'delete'}
def resize_draw(p,asset,width=5760000,maxheight=None):
    w,h=Image.open(asset).size;cx=width;cy=round(width*h/w)
    if maxheight and cy>maxheight:cy=maxheight;cx=round(maxheight*w/h)
    for x in p.xpath('.//wp:extent|.//a:xfrm/a:ext',namespaces=n):x.set('cx',str(cx));x.set('cy',str(cy))
    for x in p.xpath('.//a:srcRect',namespaces=n):x.getparent().remove(x)
    prop(p,'w:jc',{'val':'center'});prop(p,'w:ind',{'left':0,'right':0,'firstLine':0,'hanging':0});prop(p,'w:keepNext',{'val':1})
for b in root.xpath('//a:blip',namespaces=n):
    target=rm[b.get(q('r:embed'))];name=Path(target).name
    if name in asset_map:
        asset=assets/(asset_map[name]+'.png');parts['word/'+target]=asset.read_bytes()
        p=b.xpath('ancestor::w:p[1]',namespaces=n)[0]
        resize_draw(p,asset,maxheight=3150000 if name in ['image18.png','image4.png','image1.png','image6.png'] else None)
        for x in p.xpath('.//wp:docPr',namespaces=n):x.set('descr',asset_map[name]+' — Trọ Gần')

# Add two image slots by cloning an existing source figure and creating explicit relationships.
def newfigure(asset_name,rid,docid):
    p=strip_marks(deepcopy(ps[176]));asset=assets/(asset_name+'.png');name='media/trogan-'+asset_name+'.png'
    rel=E.SubElement(rels,'{http://schemas.openxmlformats.org/package/2006/relationships}Relationship');rel.set('Id',rid);rel.set('Type','http://schemas.openxmlformats.org/officeDocument/2006/relationships/image');rel.set('Target',name)
    for x in p.xpath('.//a:blip',namespaces=n):x.set(q('r:embed'),rid)
    for x in p.xpath('.//wp:docPr',namespaces=n):x.set('id',str(docid));x.set('name',asset_name);x.set('descr',asset_name+' — Trọ Gần')
    parts['word/'+name]=asset.read_bytes();resize_draw(p,asset)
    return p
moderation_h=clone(ps[174],'Kết quả duyệt tin');no_break(moderation_h)
accounts_h=clone(ps[174],'Quản lý tài khoản');no_break(accounts_h)
c17=clone(ps[191],'');caption(c17,'Tin đã duyệt hiển thị trạng thái mới',17)
c18=clone(ps[191],'');caption(c18,'Quản lý vai trò và trạng thái tài khoản',18)
before(ps[192],[moderation_h,clone(ps[175],'Sau khi chọn Duyệt, tin chuyển từ PENDING sang APPROVED và có thể xuất hiện trong danh mục công khai. Khi sửa nội dung, tin quay lại PENDING. Nút Từ chối và Ẩn giúp admin ngừng hiển thị những tin chưa phù hợp.'),newfigure('moderation','rIdTroGanModeration',101),c17,accounts_h,clone(ps[175],'Trang tài khoản cho phép tìm theo họ tên/email, chọn vai trò USER hoặc ADMIN và bật/tắt trạng thái Hoạt động. Tài khoản đang đăng nhập được đánh dấu và không có form tự thay đổi quyền. Quyền mới có hiệu lực từ request tiếp theo.'),newfigure('accounts','rIdTroGanAccounts',102),c18])

# Keep chapter page breaks, but let source screenshot subsections flow as report content.
for idx in [142,146,150,154,158,164,170,174,178,183,188]:no_break(ps[idx])
for idx in [138,142,146,150,154,158,164,170,174,178,183,188]:prop(ps[idx],'w:spacing',{'before':160,'after':80})
# Genuine results table; no invented measurement numbers.
test_table=deepcopy(tables[1]);filltable(test_table,[['Nhóm kiểm thử','Kết quả','Nội dung xác minh'],['Danh mục','Đạt','Bộ lọc kết hợp, sắp xếp, phân trang; ẩn tin chưa công khai.'],['Tài khoản và quyền','Đạt','Email trùng, đăng nhập/đăng xuất, CSRF, giả mạo role, URL admin.'],['CRUD và quản trị','Đạt','PENDING → duyệt → sửa → PENDING; quyền chủ tin, xóa và favorites.'],['Khóa và đổi quyền','Đạt','Trạng thái và quyền được đọc mới ở mỗi request.'],['Tổng tự động','10/10 ca đạt','0 failures, 0 errors, 0 skipped; Tomcat/Jasper + H2.'],['Triển khai / trình duyệt','Đạt','WAR + MariaDB; Edge desktop/mobile; GitHub Actions Java 17.']])
after=clone(ps[193],'Các ca kiểm thử được nhóm theo phạm vi sau. Kết quả chi tiết và giới hạn xác minh được lưu trong docs/VALIDATION.md; bộ H2 dùng để kiểm thử không thay thế file SQL nộp MySQL/MariaDB.')
ps[193].addnext(after);after.addnext(test_table)
prop(ps[192],'w:pageBreakBefore',{'val':1})

# Rewrite references, including actual hyperlinks, without borrowing the sample's unrelated bibliography.
refs=[('[1] Oracle. Java SE 17 API, PreparedStatement. Truy cập ngày 11/12/2026.','https://docs.oracle.com/en/java/javase/17/docs/api/java.sql/java/sql/PreparedStatement.html'),('[2] Apache Software Foundation. Apache Tomcat 10.1 Documentation. Truy cập ngày 11/12/2026.','https://tomcat.apache.org/tomcat-10.1-doc/'),('[3] MariaDB. CONSTRAINT: PRIMARY KEY, FOREIGN KEY, UNIQUE, CHECK. Truy cập ngày 11/12/2026.','https://mariadb.com/docs/server/reference/sql-statements/data-definition/constraint'),('[4] Eclipse Foundation. Jakarta Standard Tag Library 3.0. Truy cập ngày 11/12/2026.','https://jakarta.ee/specifications/tags/3.0/'),('[5] Nhóm Trọ Gần. Mã nguồn, README và tài liệu kiểm thử, 2026.','https://github.com/dieuhoale6406-code/tro-gan-jsp-servlet'),('[6] GitHub Actions. Lượt kiểm tra Java 17 số 48764727253, kết quả thành công ngày 11/12/2026.','https://github.com/dieuhoale6406-code/tro-gan-jsp-servlet/actions/runs/48764727253')]
for i,(text,url) in enumerate(refs):
    p=ps[211+i] if i<4 else clone(ps[214],'')
    setp(p,text);plain(p)
    # Source bibliography slots are fully editable; retain paragraph/run formatting and replace link anchors.
    for link in p.findall(q('w:hyperlink')):p.remove(link)
    r=E.SubElement(p,q('w:r'));E.SubElement(r,q('w:br'))
    rid='rIdTroGanReference'+str(i+1);rel=E.SubElement(rels,'{http://schemas.openxmlformats.org/package/2006/relationships}Relationship');rel.set('Id',rid);rel.set('Type','http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink');rel.set('Target',url);rel.set('TargetMode','External')
    link=E.SubElement(p,q('w:hyperlink'));link.set(q('r:id'),rid);r=E.SubElement(link,q('w:r'));rp=E.SubElement(r,q('w:rPr'));E.SubElement(rp,q('w:color')).set(q('w:val'),'0563C1');E.SubElement(rp,q('w:u')).set(q('w:val'),'single');E.SubElement(r,q('w:t')).text=url
    if i>=4:body.insert(len(body)-1,p)

footer=E.fromstring(parts['word/footer1.xml'])
for t in footer.xpath('//w:t',namespaces=n):t.text=(t.text or '').replace('Hữu Dũng - Cẩm Tuyền - Như Khoa','Văn Hiếu - Diệu Hòa - Như Ý')
if 'docProps/core.xml' not in parts:
    core=E.Element('{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}coreProperties',nsmap={'cp':'http://schemas.openxmlformats.org/package/2006/metadata/core-properties','dc':'http://purl.org/dc/elements/1.1/'})
    for name in ['title','creator','subject']:E.SubElement(core,'{http://purl.org/dc/elements/1.1/}'+name)
    ct=E.fromstring(parts['[Content_Types].xml']);o=E.SubElement(ct,'{http://schemas.openxmlformats.org/package/2006/content-types}Override');o.set('PartName','/docProps/core.xml');o.set('ContentType','application/vnd.openxmlformats-package.core-properties+xml');parts['[Content_Types].xml']=E.tostring(ct,xml_declaration=True,encoding='UTF-8',standalone=True)
    rr=E.fromstring(parts['_rels/.rels']);r=E.SubElement(rr,'{http://schemas.openxmlformats.org/package/2006/relationships}Relationship');r.set('Id','rIdTroGanCore');r.set('Type','http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties');r.set('Target','docProps/core.xml');parts['_rels/.rels']=E.tostring(rr,xml_declaration=True,encoding='UTF-8',standalone=True)
else:core=E.fromstring(parts['docProps/core.xml'])
for el in core:
    local=E.QName(el).localname
    if local=='title':el.text='Báo cáo Công nghệ Web — Website tìm kiếm nhà trọ Trọ Gần'
    if local in ['creator','lastModifiedBy']:el.text='Võ Văn Hiếu; Lê Thị Diệu Hòa; Văn Ngọc Như Ý'
    if local=='subject':el.text='Công nghệ Web, lớp học phần 24.Nh13'
for name,el in [('word/document.xml',root),('word/footer1.xml',footer),('word/_rels/document.xml.rels',rels),('docProps/core.xml',core)]:parts[name]=E.tostring(el,xml_declaration=True,encoding='UTF-8',standalone=True)
settings=E.fromstring(parts['word/settings.xml']);uf=settings.find(q('w:updateFields'))
if uf is None:uf=E.SubElement(settings,q('w:updateFields'))
uf.set(q('w:val'),'true');parts['word/settings.xml']=E.tostring(settings,xml_declaration=True,encoding='UTF-8',standalone=True)
out.parent.mkdir(exist_ok=True,parents=True)
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    for name,data in parts.items():z.writestr(name,data)
with ZipFile(src) as z:
    preserved=[name for name in z.namelist() if name not in ['word/document.xml','word/footer1.xml','word/_rels/document.xml.rels','docProps/core.xml','word/settings.xml','[Content_Types].xml','_rels/.rels'] and not (name.startswith('word/media/') and Path(name).name in asset_map)]
    assert all(parts[name]==z.read(name) for name in preserved)
assert hashlib.sha256(src.read_bytes()).hexdigest()==expected
print(json.dumps({'output':str(out),'preserved_package_parts':len(preserved),'sections':len(root.xpath('//w:sectPr',namespaces=n)),'captions':18,'tagged_code_controls':len(controls)},ensure_ascii=False))
