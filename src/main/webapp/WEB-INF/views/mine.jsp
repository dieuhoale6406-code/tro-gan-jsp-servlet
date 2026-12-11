<%@ include file="header.jspf" %>
<div class="page-heading split">
<div>
<p class="eyebrow">KHÔNG GIAN CỦA BẠN</p>
<h1>Tin đăng của tôi</h1>
<p>Xin chào <c:out value="${currentUser.name}"/>. Theo dõi và cập nhật các phòng bạn đang cho thuê.</p>
</div><a class="button" href="${ctx}/account/new">Đăng tin mới</a>
</div>
<c:if test="${empty rooms}">
<div class="empty">
<h2>Bạn chưa đăng tin nào</h2>
<p>Thêm phòng đầu tiên để bắt đầu tìm người thuê.</p>
</div>
</c:if>
<c:if test="${not empty rooms}">
<div class="table-wrap">
<table>
<thead>
<tr>
<th scope="col">Tin đăng</th>
<th scope="col">Giá / tháng</th>
<th scope="col">Trạng thái</th>
<th scope="col">Thao tác</th>
</tr>
</thead>
<tbody>
<c:forEach items="${rooms}" var="room">
<tr>
<td><a class="table-title" href="${ctx}/room?id=${room.id}"><c:out value="${room.title}"/></a><small><c:out value="${room.district}"/> — ${room.available ? 'Còn phòng' : 'Đã cho thuê'}</small>
</td>
<td><fmt:formatNumber value="${room.price}" maxFractionDigits="0"/> đ</td>
<td><span class="badge"><c:out value="${room.statusLabel}"/></span>
</td>
<td>
<div class="actions"><a class="button secondary small" href="${ctx}/account/edit?id=${room.id}">Sửa</a>
<form action="${ctx}/account/delete" method="post" data-confirm="Xóa tin đăng này? Thao tác này không thể hoàn tác."><input type="hidden" name="csrf" value="${sessionScope.csrf}"><input type="hidden" name="id" value="${room.id}"><button class="danger small" type="submit">Xóa</button>
</form>
</div>
</td>
</tr>
</c:forEach>
</tbody>
</table>
</div>
</c:if><%@ include file="footer.jspf" %>
