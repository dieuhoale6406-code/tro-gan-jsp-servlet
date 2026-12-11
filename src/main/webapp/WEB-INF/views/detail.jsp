<%@ include file="header.jspf" %>
<a class="back" href="${ctx}/rooms">← Quay lại danh sách phòng</a>
<div class="detail-layout">
  <article class="detail-card">
    <div class="detail-visual">
      <img src="${ctx}${room.imagePath}" alt="<c:out value='${room.title}'/>" width="960" height="540">
    </div>
    <div class="detail-tags">
      <span class="chip"><c:out value="${room.district}"/></span>
      <span class="chip subtle"><c:out value="${room.type}"/></span>
      <span class="badge ${room.available ? 'green' : 'muted-badge'}">${room.available ? 'Còn phòng' : 'Đã cho thuê'}</span>
      <c:if test="${room.status != 'APPROVED'}">
        <span class="badge ${room.statusCssClass}"><c:out value="${room.statusLabel}"/></span>
      </c:if>
    </div>
    <h1><c:out value="${room.title}"/></h1>
    <p class="muted"><c:out value="${room.address}"/></p>
    <div class="spec-grid">
      <div class="spec-item">
        <span>Giá thuê</span>
        <strong class="accent"><fmt:formatNumber value="${room.price}" maxFractionDigits="0"/> đ/tháng</strong>
      </div>
      <div class="spec-item">
        <span>Diện tích</span>
        <strong><fmt:formatNumber value="${room.area}" maxFractionDigits="1"/> m²</strong>
      </div>
      <div class="spec-item">
        <span>Ngày đăng</span>
        <strong><c:out value="${room.createdAtFormatted}"/></strong>
      </div>
    </div>
    <h2>Mô tả chi tiết</h2>
    <p class="description"><c:out value="${room.description}"/></p>
    <p class="muted meta-foot">Mã tin #${room.id} · Đăng lúc <c:out value="${room.createdAtFormatted}"/></p>
  </article>
  <aside class="contact-panel">
    <p class="contact-label">Giá thuê hàng tháng</p>
    <p class="price large"><fmt:formatNumber value="${room.price}" maxFractionDigits="0"/> <small>đ/tháng</small></p>
    <hr>
    <h2>Liên hệ người đăng</h2>
    <p class="owner-name"><c:out value="${room.ownerName}"/></p>
    <a class="button full" href="tel:<c:out value='${room.phone}'/>">Gọi ngay: <c:out value="${room.phone}"/></a>
    <c:choose>
      <c:when test="${not empty currentUser}">
        <c:choose>
          <c:when test="${room.status == 'APPROVED'}">
            <form action="${ctx}/account/favorite" method="post">
              <input type="hidden" name="csrf" value="${sessionScope.csrf}">
              <input type="hidden" name="id" value="${room.id}">
              <input type="hidden" name="operation" value="${saved ? 'remove' : 'save'}">
              <button class="secondary full" type="submit">${saved ? 'Bỏ lưu phòng' : 'Lưu phòng này'}</button>
            </form>
          </c:when>
          <c:otherwise>
            <p class="pending-note">Tin đang ở trạng thái <strong><c:out value="${room.statusLabel}"/></strong> nên chưa thể lưu vào danh sách yêu thích.</p>
          </c:otherwise>
        </c:choose>
        <c:if test="${currentUser.id == room.ownerId or currentUser.admin}">
          <a class="text-link" href="${ctx}/account/edit?id=${room.id}${currentUser.admin and currentUser.id != room.ownerId ? '&from=admin' : ''}">Chỉnh sửa thông tin tin</a>
        </c:if>
      </c:when>
      <c:otherwise>
        <a class="button secondary full" href="${ctx}/login">Đăng nhập để lưu phòng</a>
      </c:otherwise>
    </c:choose>
    <p class="small-text">Hãy xem phòng trực tiếp và kiểm tra rõ các chi phí điện, nước, tiền cọc trước khi giao dịch.</p>
  </aside>
</div>
<%@ include file="footer.jspf" %>
