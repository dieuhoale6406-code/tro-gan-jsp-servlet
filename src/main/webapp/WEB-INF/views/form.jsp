<%@ include file="header.jspf" %><a class="back" href="${ctx}/account/rooms">← Tin của tôi</a>
<div class="page-heading">
<p class="eyebrow">QUẢN LÝ TIN ĐĂNG</p>
<h1>${not empty room or not empty param.id ? 'Chỉnh sửa tin đăng' : 'Đăng phòng cho thuê'}</h1>
<p>Tin mới và nội dung chỉnh sửa sẽ được admin duyệt trước khi hiển thị.</p>
</div>
<div class="form-layout">
<form class="panel stack" action="${ctx}/account/save" method="post"><input type="hidden" name="csrf" value="${sessionScope.csrf}"><input type="hidden" name="id" value="<c:out value='${submitted ? param.id : room.id}'/>">
<c:if test="${not empty error}">
<p class="error" role="alert"><c:out value="${error}"/>
</p>
</c:if>
<label for="title">Tiêu đề tin<input id="title" name="title" required minlength="10" maxlength="150" value="<c:out value='${submitted ? param.title : room.title}'/>" placeholder="Ví dụ: Phòng trọ có gác gần Đại học Bách khoa">
</label>
<div class="form-row">
<label for="districtId">Khu vực<select id="districtId" name="districtId" required><option value="">Chọn khu vực</option>
<c:forEach items="${districts}" var="d"><option value="${d.id}" ${(submitted ? param.districtId : room.districtId) == d.id ? 'selected' : ''}><c:out value="${d.name}"/></option>
</c:forEach></select>
</label>
<label for="type">Loại phòng<select id="type" name="type" required>
<c:forEach items="${['Phòng trọ','Căn hộ mini','Ở ghép']}" var="t"><option ${(submitted ? param.type : room.type) == t ? 'selected' : ''}><c:out value="${t}"/></option>
</c:forEach></select>
</label>
</div>
<label for="address">Địa chỉ cụ thể<input id="address" name="address" required minlength="5" maxlength="255" value="<c:out value='${submitted ? param.address : room.address}'/>" placeholder="Số nhà, tên đường, phường">
</label>
<div class="form-row">
<label for="price">Giá thuê (đ / tháng)<input id="price" name="price" type="number" min="100000" max="100000000" step="1000" required value="<c:out value='${submitted ? param.price : room.price}'/>">
</label>
<label for="area">Diện tích (m²)<input id="area" name="area" type="number" min="1" max="1000" step="0.1" required value="<c:out value='${submitted ? param.area : room.area}'/>">
</label>
</div>
<label for="description">Mô tả phòng<textarea id="description" name="description" rows="7" required minlength="20" maxlength="5000" placeholder="Tiện nghi, chi phí điện nước, điều kiện thuê..."><c:out value="${submitted ? param.description : room.description}"/></textarea>
</label>
<label class="check" for="available"><input id="available" name="available" type="checkbox" ${(submitted ? param.available == 'on' : empty room or room.available) ? 'checked' : ''}> Phòng hiện còn trống</label>
<div class="actions"><button type="submit">Lưu và gửi duyệt</button><a class="button secondary" href="${ctx}/account/rooms">Hủy</a>
</div>
</form>
<aside class="form-help">
<h2>Thông tin rõ ràng,<br>dễ tìm người thuê.</h2>
<p>Ghi đúng giá thuê theo tháng, diện tích sử dụng và địa chỉ.</p>
<p>Nêu riêng các khoản điện, nước, internet và tiền cọc trong mô tả.</p>
<p>Số liên hệ là số điện thoại bạn đã dùng khi đăng ký tài khoản.</p>
<p class="small-text">Sơ đồ trên thẻ phòng chỉ mang tính minh họa. Website không hỗ trợ tải ảnh trong phạm vi bài tập này.</p>
</aside>
</div><%@ include file="footer.jspf" %>
