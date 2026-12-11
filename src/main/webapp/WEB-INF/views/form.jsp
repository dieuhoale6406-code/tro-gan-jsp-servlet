<%@ include file="header.jspf" %>
<c:set var="backPath" value="${adminFlow ? '/admin/rooms' : '/account/rooms'}"/>
<c:set var="backLabel" value="${adminFlow ? '← Quản lý tin đăng' : '← Tin của tôi'}"/>
<a class="back" href="${ctx}${backPath}">${backLabel}</a>
<div class="page-heading">
  <h1>${not empty room or not empty param.id ? 'Chỉnh sửa tin đăng' : 'Đăng phòng cho thuê'}</h1>
  <p>${adminFlow ? 'Chỉnh sửa thông tin tin đăng trực tiếp từ trang quản trị.' : 'Tin mới và nội dung sau khi chỉnh sửa sẽ được quản trị viên duyệt trước khi hiển thị công khai.'}</p>
</div>
<div class="form-layout">
  <form class="panel stack" action="${ctx}/account/save" method="post">
    <input type="hidden" name="csrf" value="${sessionScope.csrf}">
    <input type="hidden" name="id" value="<c:out value='${submitted ? param.id : room.id}'/>">
    <c:if test="${adminFlow}"><input type="hidden" name="from" value="admin"></c:if>
    <c:if test="${not empty error}">
      <p class="error" role="alert"><c:out value="${error}"/></p>
    </c:if>
    <label for="title">Tiêu đề tin
      <input id="title" name="title" required minlength="10" maxlength="150" value="<c:out value='${submitted ? param.title : room.title}'/>" placeholder="Ví dụ: Phòng trọ có gác gần Đại học Bách khoa">
    </label>
    <div class="form-row">
      <label for="districtId">Khu vực
        <select id="districtId" name="districtId" required>
          <option value="">Chọn khu vực</option>
          <c:forEach items="${districts}" var="d">
            <option value="${d.id}" ${(submitted ? param.districtId : room.districtId) == d.id ? 'selected' : ''}><c:out value="${d.name}"/></option>
          </c:forEach>
        </select>
      </label>
      <label for="type">Loại phòng
        <select id="type" name="type" required>
          <c:forEach items="${['Phòng trọ','Căn hộ mini','Ở ghép']}" var="t">
            <option ${(submitted ? param.type : room.type) == t ? 'selected' : ''}><c:out value="${t}"/></option>
          </c:forEach>
        </select>
      </label>
    </div>
    <label for="address">Địa chỉ cụ thể
      <input id="address" name="address" required minlength="5" maxlength="255" value="<c:out value='${submitted ? param.address : room.address}'/>" placeholder="Số nhà, tên đường, phường">
    </label>
    <div class="form-row">
      <label for="price">Giá thuê (đ / tháng)
        <input id="price" name="price" type="number" min="100000" max="100000000" step="1000" required value="<c:out value='${submitted ? param.price : room.priceInput}'/>">
      </label>
      <label for="area">Diện tích (m²)
        <input id="area" name="area" type="number" min="1" max="1000" step="0.1" required value="<c:out value='${submitted ? param.area : room.areaInput}'/>">
      </label>
    </div>
    <label for="description">Mô tả phòng
      <textarea id="description" name="description" rows="7" required minlength="20" maxlength="5000" placeholder="Tiện nghi, chi phí điện nước, tiền cọc, giờ giấc..."><c:out value="${submitted ? param.description : room.description}"/></textarea>
    </label>
    <label class="check" for="available">
      <input id="available" name="available" type="checkbox" ${(submitted ? param.available == 'on' : empty room or room.available) ? 'checked' : ''}>
      Phòng hiện còn trống
    </label>
    <div class="actions">
      <button type="submit">${adminFlow ? 'Lưu thay đổi' : 'Lưu và gửi duyệt'}</button>
      <a class="button secondary" href="${ctx}${backPath}">Hủy</a>
    </div>
  </form>
  <aside class="form-help panel-soft">
    <h2>Lưu ý khi đăng tin</h2>
    <ul>
      <li>Nhập đúng giá thuê theo tháng (VNĐ), diện tích sử dụng và địa chỉ dễ tìm.</li>
      <li>Ghi rõ giá điện, nước, internet, phí gửi xe và điều kiện đặt cọc trong mô tả.</li>
      <li>Số điện thoại liên hệ lấy tự động từ tài khoản bạn đang đăng nhập.</li>
    </ul>
  </aside>
</div>
<%@ include file="footer.jspf" %>
