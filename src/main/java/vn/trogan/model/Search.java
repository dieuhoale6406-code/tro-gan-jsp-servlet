package vn.trogan.model;

import jakarta.servlet.http.HttpServletRequest;
import java.math.BigDecimal;

public record Search(
    String q,
    long district,
    BigDecimal min,
    BigDecimal max,
    BigDecimal area,
    String type,
    String sort,
    int page) {
  public static Search from(HttpServletRequest r) {
    try {
      String q = value(r, "q"), type = value(r, "type"), sort = value(r, "sort");
      if (q.length() > 100
          || !java.util.Set.of("", "Phòng trọ", "Căn hộ mini", "Ở ghép").contains(type)
          || !java.util.Set.of("", "newest", "price_asc", "price_desc").contains(sort))
        throw new IllegalArgumentException();
      long district = value(r, "district").isEmpty() ? 0 : Long.parseLong(value(r, "district"));
      int page = value(r, "page").isEmpty() ? 1 : Integer.parseInt(value(r, "page"));
      BigDecimal min = money(r, "min"), max = money(r, "max"), area = money(r, "area");
      if (district < 0
          || page < 1
          || page > 100000
          || (max != null && min != null && min.compareTo(max) > 0))
        throw new IllegalArgumentException();
      return new Search(q, district, min, max, area, type, sort, page);
    } catch (RuntimeException e) {
      throw new IllegalArgumentException(
          "Bộ lọc không hợp lệ. Hãy kiểm tra khoảng giá, diện tích và số trang.");
    }
  }

  private static BigDecimal money(HttpServletRequest r, String key) {
    String v = value(r, key);
    if (v.isEmpty()) return null;
    BigDecimal n = new BigDecimal(v);
    if (n.signum() < 0 || n.compareTo(new BigDecimal("1000000000")) > 0 || n.scale() > 2)
      throw new IllegalArgumentException();
    return n;
  }

  public Search withPage(int newPage) {
    return new Search(q, district, min, max, area, type, sort, Math.max(1, newPage));
  }

  private static String value(HttpServletRequest r, String key) {
    String s = r.getParameter(key);
    return s == null ? "" : s.trim();
  }
}
