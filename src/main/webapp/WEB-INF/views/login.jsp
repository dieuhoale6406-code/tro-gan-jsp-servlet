<%@ include file="header.jspf" %>
<section class="auth-center">
  <div class="panel">
    <h1>Đăng nhập Trọ Gần</h1>
    <p class="muted auth-sub">Đăng nhập để lưu phòng quan tâm và quản lý tin cho thuê của bạn.</p>
    <c:if test="${not empty error}">
      <p class="error" role="alert"><c:out value="${error}"/></p>
    </c:if>
    <form action="${ctx}/login" method="post" class="stack">
      <input type="hidden" name="csrf" value="${sessionScope.csrf}">
      <label for="email">Email
        <input id="email" type="email" name="email" value="<c:out value='${param.email}'/>" required maxlength="150" autocomplete="username" placeholder="ten@example.com">
      </label>
      <label for="password">Mật khẩu
        <input id="password" type="password" name="password" required maxlength="128" autocomplete="current-password" placeholder="Nhập mật khẩu">
      </label>
      <button type="submit">Đăng nhập</button>
    </form>
    <div class="auth-foot">
      <span>Chưa có tài khoản? <a class="text-link" href="${ctx}/register">Đăng ký</a></span>
      <a class="muted" href="${ctx}/rooms">← Xem phòng</a>
    </div>
  </div>
</section>
<%@ include file="footer.jspf" %>
