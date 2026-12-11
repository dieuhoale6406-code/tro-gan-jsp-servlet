<%@ include file="header.jspf" %>
<section class="empty error-page">
  <h1>Chưa thể thực hiện yêu cầu</h1>
  <c:choose>
    <c:when test="${not empty error}">
      <p><c:out value="${error}"/></p>
    </c:when>
    <c:otherwise>
      <p>Trang không tồn tại, thông tin chưa hợp lệ hoặc bạn không có quyền truy cập.<br>Nếu hệ thống đang bận, vui lòng thử lại sau.</p>
    </c:otherwise>
  </c:choose>
  <a class="button" href="${ctx}/rooms">Về trang tìm phòng</a>
</section>
<%@ include file="footer.jspf" %>
