<%@ include file="header.jspf" %>
<form class="search-panel" action="${ctx}/rooms" method="get">
  <div class="search-header">
    <div>
      <h1>Tìm phòng trọ tại Đà Nẵng</h1>
      <p>Tra cứu phòng theo khu vực, mức giá, diện tích và liên hệ trực tiếp người đăng.</p>
    </div>
    <span class="result-pill"><c:out value="${total}"/> phòng đang hiển thị</span>
  </div>
  <div class="search-top">
    <label class="grow" for="q">Từ khóa / địa chỉ
      <input id="q" name="q" maxlength="100" placeholder="Tên đường, trường học, phường hoặc từ khóa..." value="<c:out value='${param.q}'/>">
    </label>
    <label for="district">Khu vực
      <select id="district" name="district">
        <option value="">Tất cả khu vực</option>
        <c:forEach items="${districts}" var="d">
          <option value="${d.id}" ${param.district == d.id ? 'selected' : ''}><c:out value="${d.name}"/></option>
        </c:forEach>
      </select>
    </label>
    <label for="type">Loại phòng
      <select id="type" name="type">
        <option value="">Tất cả loại phòng</option>
        <c:forEach items="${['Phòng trọ','Căn hộ mini','Ở ghép']}" var="t">
          <option ${param.type == t ? 'selected' : ''}><c:out value="${t}"/></option>
        </c:forEach>
      </select>
    </label>
    <button type="submit">Tìm phòng</button>
  </div>
  <div class="search-bottom">
    <label for="min">Giá từ (đ)
      <input id="min" type="number" name="min" min="0" max="1000000000" step="100000" placeholder="Không giới hạn" value="<c:out value='${param.min}'/>">
    </label>
    <label for="max">Giá đến (đ)
      <input id="max" type="number" name="max" min="0" max="1000000000" step="100000" placeholder="Không giới hạn" value="<c:out value='${param.max}'/>">
    </label>
    <label for="area">Diện tích từ (m²)
      <input id="area" type="number" name="area" min="0" max="1000" placeholder="Bất kỳ" value="<c:out value='${param.area}'/>">
    </label>
    <label for="sort">Sắp xếp
      <select id="sort" name="sort">
        <option value="newest">Mới đăng</option>
        <option value="price_asc" ${param.sort == 'price_asc' ? 'selected' : ''}>Giá thấp trước</option>
        <option value="price_desc" ${param.sort == 'price_desc' ? 'selected' : ''}>Giá cao trước</option>
      </select>
    </label>
    <a href="${ctx}/rooms" class="reset">Xóa bộ lọc</a>
  </div>
</form>

<div class="section-heading">
  <h2>Phòng đang được đăng</h2>
  <p><c:out value="${total}"/> kết quả</p>
</div>
<%@ include file="cards.jspf" %>
<c:if test="${pages > 1}">
  <nav class="pagination" aria-label="Phân trang">
    <c:forEach begin="1" end="${pages}" var="n">
      <c:if test="${n == 1 or n == pages or (n >= page-2 and n <= page+2)}">
        <c:url var="pageUrl" value="/rooms">
          <c:param name="q" value="${param.q}"/>
          <c:param name="district" value="${param.district}"/>
          <c:param name="min" value="${param.min}"/>
          <c:param name="max" value="${param.max}"/>
          <c:param name="area" value="${param.area}"/>
          <c:param name="type" value="${param.type}"/>
          <c:param name="sort" value="${param.sort}"/>
          <c:param name="page" value="${n}"/>
        </c:url>
        <a class="${page == n ? 'active' : ''}" href="<c:out value='${pageUrl}'/>" ${page == n ? 'aria-current="page"' : ''}>${n}</a>
      </c:if>
    </c:forEach>
  </nav>
</c:if>
<%@ include file="footer.jspf" %>
