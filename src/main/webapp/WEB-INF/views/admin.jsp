<%@ include file="header.jspf" %>
<div class="page-heading">
<p class="eyebrow">QUẢN TRỊ HỆ THỐNG</p>
<h1>${tab == 'users' ? 'Quản lý tài khoản' : 'Quản lý tin đăng'}</h1>
<p>Kiểm tra thông tin và giữ nội dung trên Trọ Gần rõ ràng, hữu ích.</p>
</div>
<nav class="tabs" aria-label="Quản trị"><a class="${tab == 'rooms' ? 'selected' : ''}" href="${ctx}/admin/rooms">Tin đăng</a><a class="${tab == 'users' ? 'selected' : ''}" href="${ctx}/admin/users">Tài khoản</a>
</nav>
<form class="admin-search" method="get">
<label class="grow" for="q">Tìm kiếm<input id="q" name="q" maxlength="100" placeholder="${tab == 'users' ? 'Họ tên hoặc email' : 'Tiêu đề tin đăng'}" value="<c:out value='${param.q}'/>">
</label>
<c:if test="${tab == 'rooms'}">
<label for="status">Trạng thái<select id="status" name="status"><option value="">Tất cả</option><option value="PENDING" ${param.status == 'PENDING' ? 'selected' : ''}>Chờ duyệt</option><option value="APPROVED" ${param.status == 'APPROVED' ? 'selected' : ''}>Đã duyệt</option><option value="REJECTED" ${param.status == 'REJECTED' ? 'selected' : ''}>Từ chối</option><option value="HIDDEN" ${param.status == 'HIDDEN' ? 'selected' : ''}>Đã ẩn</option></select>
</label>
</c:if><button type="submit">Tìm kiếm</button>
</form>
<div class="table-wrap">
<c:choose>
<c:when test="${tab == 'users'}">
<table>
<thead>
<tr>
<th scope="col">Tài khoản</th>
<th scope="col">Liên hệ</th>
<th scope="col">Phân quyền và trạng thái</th>
</tr>
</thead>
<tbody>
<c:forEach items="${users}" var="u">
<tr>
<td><strong><c:out value="${u.name}"/></strong><small>#${u.id}</small>
</td>
<td><c:out value="${u.email}"/><small><c:out value="${u.phone}"/></small>
</td>
<td>
<c:choose>
<c:when test="${u.id == currentUser.id}">ADMIN — Đang đăng nhập</c:when>
<c:otherwise>
<form class="actions" action="${ctx}/admin/access" method="post"><input type="hidden" name="csrf" value="${sessionScope.csrf}"><input type="hidden" name="id" value="${u.id}">
<label class="sr-only" for="role-${u.id}">Vai trò tài khoản ${u.id}</label><select name="role" id="role-${u.id}"><option value="USER" ${u.role == 'USER' ? 'selected' : ''}>USER</option><option value="ADMIN" ${u.role == 'ADMIN' ? 'selected' : ''}>ADMIN</option></select>
<label class="check"><input type="checkbox" name="active" ${u.active ? 'checked' : ''}> Hoạt động</label><button class="small" type="submit">Lưu</button>
</form>
</c:otherwise>
</c:choose>
</td>
</tr>
</c:forEach>
<c:if test="${empty users}">
<tr>
<td colspan="3">Không tìm thấy tài khoản.</td>
</tr>
</c:if>
</tbody>
</table>
</c:when>
<c:otherwise>
<table>
<thead>
<tr>
<th scope="col">Tin đăng</th>
<th scope="col">Người đăng</th>
<th scope="col">Trạng thái</th>
<th scope="col">Thao tác</th>
</tr>
</thead>
<tbody>
<c:forEach items="${rooms}" var="room">
<tr>
<td><a class="table-title" href="${ctx}/room?id=${room.id}"><c:out value="${room.title}"/></a><small><fmt:formatNumber value="${room.price}" maxFractionDigits="0"/> đ / tháng</small>
</td>
<td><c:out value="${room.ownerName}"/>
</td>
<td><span class="badge"><c:out value="${room.statusLabel}"/></span>
</td>
<td>
<form action="${ctx}/admin/moderate" method="post" class="actions"><input type="hidden" name="csrf" value="${sessionScope.csrf}"><input type="hidden" name="id" value="${room.id}"><button name="status" value="APPROVED" class="small">Duyệt</button><button name="status" value="REJECTED" class="secondary small">Từ chối</button><button name="status" value="HIDDEN" class="secondary small">Ẩn</button>
</form>
<div class="actions spaced"><a class="text-link" href="${ctx}/account/edit?id=${room.id}">Sửa</a>
<form action="${ctx}/account/delete" method="post" data-confirm="Xóa vĩnh viễn tin này?"><input type="hidden" name="csrf" value="${sessionScope.csrf}"><input type="hidden" name="id" value="${room.id}"><button class="link-button danger-text">Xóa</button>
</form>
</div>
</td>
</tr>
</c:forEach>
<c:if test="${empty rooms}">
<tr>
<td colspan="4">Không tìm thấy tin đăng.</td>
</tr>
</c:if>
</tbody>
</table>
</c:otherwise>
</c:choose>
</div><%@ include file="footer.jspf" %>
