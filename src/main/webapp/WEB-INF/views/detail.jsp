<%@ include file="header.jspf" %><a class="back" href="${ctx}/rooms">← Tất cả phòng</a>
<div class="detail-layout">
<article>
<div class="detail-visual"><img src="${ctx}/assets/room.svg" alt="Sơ đồ phòng minh họa, không phải ảnh thực tế" width="720" height="360">
</div>
<p class="eyebrow"><c:out value="${room.type}"/> / <c:out value="${room.district}"/>
</p>
<h1><c:out value="${room.title}"/>
</h1>
<p class="muted"><c:out value="${room.address}"/>
</p>
<div class="facts"><span><strong><fmt:formatNumber value="${room.area}" maxFractionDigits="1"/></strong> m²</span><span class="badge ${room.available ? 'green' : ''}">${room.available ? 'Còn phòng' : 'Đã cho thuê'}</span><span><c:out value="${room.statusLabel}"/></span>
</div>
<h2>Thông tin phòng</h2>
<p class="description"><c:out value="${room.description}"/>
</p>
<p class="muted">Mã tin #${room.id} — Ngày đăng <c:out value="${room.createdAt}"/>
</p>
</article>
<aside class="contact-panel">
<p>Giá thuê mỗi tháng</p>
<p class="price large"><fmt:formatNumber value="${room.price}" maxFractionDigits="0"/> <small>đ</small>
</p><hr>
<h2>Liên hệ người đăng</h2>
<p><c:out value="${room.ownerName}"/>
</p><a class="button full" href="tel:<c:out value='${room.phone}'/>"><c:out value="${room.phone}"/></a>
<c:choose>
<c:when test="${not empty currentUser}">
<form action="${ctx}/account/favorite" method="post"><input type="hidden" name="csrf" value="${sessionScope.csrf}"><input type="hidden" name="id" value="${room.id}"><input type="hidden" name="operation" value="${saved ? 'remove' : 'save'}"><button class="secondary full" type="submit">${saved ? 'Bỏ lưu phòng' : 'Lưu phòng này'}</button>
</form>
<c:if test="${currentUser.id == room.ownerId or currentUser.admin}"><a class="text-link" href="${ctx}/account/edit?id=${room.id}">Chỉnh sửa thông tin tin</a>
</c:if>
</c:when>
<c:otherwise><a class="button secondary full" href="${ctx}/login">Đăng nhập để lưu phòng</a>
</c:otherwise>
</c:choose>
<p class="small-text">Thông tin do người đăng cung cấp. Hãy xem phòng và thống nhất chi phí trực tiếp trước khi đặt cọc.</p>
</aside>
</div><%@ include file="footer.jspf" %>
