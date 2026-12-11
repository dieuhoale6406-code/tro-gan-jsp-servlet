<%@ include file="header.jspf" %>
<section class="auth-center">
  <div class="panel">
    <h1>Tạo tài khoản</h1>
    <p class="muted auth-sub">Đăng ký tài khoản miễn phí để lưu phòng và đăng tin cho thuê tại Đà Nẵng.</p>
    <c:if test="${not empty error}">
      <p class="error" role="alert"><c:out value="${error}"/></p>
    </c:if>
    <form action="${ctx}/register" method="post" class="stack">
      <input type="hidden" name="csrf" value="${sessionScope.csrf}">
      <label for="name">Họ và tên
        <input id="name" name="name" value="<c:out value='${param.name}'/>" required minlength="2" maxlength="80" autocomplete="name" placeholder="Nguyễn Văn A">
      </label>
      <label for="email">Email
        <input id="email" type="email" name="email" value="<c:out value='${param.email}'/>" required maxlength="150" autocomplete="email" placeholder="ten@example.com">
      </label>
      <label for="phone">Số điện thoại
        <input id="phone" type="tel" name="phone" value="<c:out value='${param.phone}'/>" required pattern="0[0-9]{9,10}" maxlength="11" autocomplete="tel" placeholder="090xxxxxxx">
      </label>
      <label for="password">Mật khẩu (8–128 ký tự)
        <input id="password" type="password" name="password" required minlength="8" maxlength="128" autocomplete="new-password">
      </label>
      <label for="confirm">Nhập lại mật khẩu
        <input id="confirm" type="password" name="confirm" required minlength="8" maxlength="128" autocomplete="new-password">
      </label>
      <button type="submit">Tạo tài khoản</button>
    </form>
    <div class="auth-foot">
      <span>Đã có tài khoản? <a class="text-link" href="${ctx}/login">Đăng nhập</a></span>
      <a class="muted" href="${ctx}/rooms">← Xem phòng</a>
    </div>
  </div>
</section>
<%@ include file="footer.jspf" %>
