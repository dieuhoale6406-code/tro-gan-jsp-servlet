package vn.trogan.service;

import jakarta.servlet.http.HttpServletRequest;
import java.math.BigDecimal;
import java.util.Set;
import vn.trogan.model.Room;

public final class Validation {
  private Validation() {}

  public static String text(HttpServletRequest r, String key, int min, int max, String label) {
    String s = r.getParameter(key);
    s = s == null ? "" : s.trim();
    if (s.length() < min || s.length() > max)
      throw new IllegalArgumentException(label + " phải có từ " + min + " đến " + max + " ký tự.");
    return s;
  }

  public static String email(HttpServletRequest r) {
    String s = text(r, "email", 5, 150, "Email").toLowerCase(java.util.Locale.ROOT);
    if (!s.matches("^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$"))
      throw new IllegalArgumentException("Email không hợp lệ.");
    return s;
  }

  public static String phone(HttpServletRequest r) {
    String s = text(r, "phone", 10, 11, "Số điện thoại");
    if (!s.matches("0[0-9]{9,10}"))
      throw new IllegalArgumentException("Số điện thoại phải bắt đầu bằng 0 và có 10–11 chữ số.");
    return s;
  }

  public static String password(HttpServletRequest r) {
    String s = r.getParameter("password");
    if (s == null || s.length() < 8 || s.length() > 128)
      throw new IllegalArgumentException("Mật khẩu phải có 8–128 ký tự.");
    if (!s.equals(r.getParameter("confirm")))
      throw new IllegalArgumentException("Mật khẩu xác nhận chưa khớp.");
    return s;
  }

  public static long id(HttpServletRequest r) {
    try {
      long id = Long.parseLong(r.getParameter("id"));
      if (id < 1) throw new NumberFormatException();
      return id;
    } catch (RuntimeException e) {
      throw new IllegalArgumentException("Mã dữ liệu không hợp lệ.");
    }
  }

  public static Room room(HttpServletRequest r, long id, long owner) {
    String title = text(r, "title", 10, 150, "Tiêu đề"),
        description = text(r, "description", 20, 5000, "Mô tả"),
        address = text(r, "address", 5, 255, "Địa chỉ");
    String type = text(r, "type", 1, 30, "Loại phòng");
    if (!Set.of("Phòng trọ", "Căn hộ mini", "Ở ghép").contains(type))
      throw new IllegalArgumentException("Loại phòng không hợp lệ.");
    try {
      long district = Long.parseLong(r.getParameter("districtId"));
      if (district < 1) throw new NumberFormatException();
      BigDecimal price = new BigDecimal(r.getParameter("price")),
          area = new BigDecimal(r.getParameter("area"));
      if (price.compareTo(new BigDecimal("100000")) < 0
          || price.compareTo(new BigDecimal("100000000")) > 0
          || area.compareTo(BigDecimal.ONE) < 0
          || area.compareTo(new BigDecimal("1000")) > 0
          || price.scale() > 2
          || area.scale() > 2) throw new NumberFormatException();
      return new Room(
          id,
          owner,
          title,
          description,
          address,
          district,
          "",
          price,
          area,
          type,
          "on".equals(r.getParameter("available")),
          "PENDING",
          "",
          "",
          "");
    } catch (RuntimeException e) {
      throw new IllegalArgumentException(
          "Giá phải từ 100.000 đến 100.000.000 đồng; diện tích từ 1 đến 1.000 m²; khu vực phải hợp"
              + " lệ.");
    }
  }
}
