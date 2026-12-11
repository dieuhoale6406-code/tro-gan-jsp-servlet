<%@ include file="header.jspf" %>
<section class="auth-layout">
<div class="auth-copy">
<p class="eyebrow">THAM GIA TRỌ GẦN</p>
<h1>Chỗ ở mới,<br>bắt đầu từ đây.</h1>
<p>Một tài khoản để lưu phòng phù hợp, đăng tin và theo dõi trạng thái tin của bạn.</p><a href="${ctx}/rooms">← Tiếp tục xem phòng</a>
</div>
<div class="panel">
<h2>Tạo tài khoản</h2>
<c:if test="${not empty error}">
<p class="error" role="alert"><c:out value="${error}"/>
</p>
</c:if>
<form action="${ctx}/register" method="post" class="stack"><input type="hidden" name="csrf" value="${sessionScope.csrf}">
<label for="name">Họ và tên<input id="name" name="name" value="<c:out value='${param.name}'/>" required minlength="2" maxlength="80" autocomplete="name">
</label>
<label for="email">Email<input id="email" type="email" name="email" value="<c:out value='${param.email}'/>" required maxlength="150" autocomplete="email">
</label>
<label for="phone">Số điện thoại<input id="phone" type="tel" name="phone" value="<c:out value='${param.phone}'/>" required pattern="0[0-9]{9,10}" maxlength="11" autocomplete="tel">
</label>
<label for="password">Mật khẩu (8–128 ký tự)<input id="password" type="password" name="password" required minlength="8" maxlength="128" autocomplete="new-password">
</label>
<label for="confirm">Nhập lại mật khẩu<input id="confirm" type="password" name="confirm" required minlength="8" maxlength="128" autocomplete="new-password">
</label><button type="submit">Tạo tài khoản</button>
</form>
<p class="small-text">Đã có tài khoản? <a class="text-link" href="${ctx}/login">Đăng nhập</a>
</p>
</div>
</section><%@ include file="footer.jspf" %>
