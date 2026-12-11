<%@ include file="header.jspf" %>
<section class="auth-layout">
<div class="auth-copy">
<p class="eyebrow">CHÀO MỪNG TRỞ LẠI</p>
<h1>Tìm phòng.<br>Lưu lựa chọn.<br>An tâm chuyển đến.</h1>
<p>Đăng nhập để lưu phòng yêu thích và quản lý tin đăng của bạn.</p><a href="${ctx}/rooms">← Tiếp tục xem phòng</a>
</div>
<div class="panel">
<h2>Đăng nhập</h2>
<p class="muted">Chưa có tài khoản? <a class="text-link" href="${ctx}/register">Đăng ký</a>
</p>
<c:if test="${not empty error}">
<p class="error" role="alert"><c:out value="${error}"/>
</p>
</c:if>
<form action="${ctx}/login" method="post" class="stack"><input type="hidden" name="csrf" value="${sessionScope.csrf}">
<label for="email">Email<input id="email" type="email" name="email" value="<c:out value='${param.email}'/>" required maxlength="150" autocomplete="username">
</label>
<label for="password">Mật khẩu<input id="password" type="password" name="password" required maxlength="128" autocomplete="current-password">
</label><button type="submit">Đăng nhập</button>
</form>
</div>
</section><%@ include file="footer.jspf" %>
