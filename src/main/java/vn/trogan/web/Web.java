package vn.trogan.web;

import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import vn.trogan.model.User;

public final class Web {
  private Web() {}

  public static User user(HttpServletRequest r) {
    return (User) r.getAttribute("currentUser");
  }

  public static void view(HttpServletRequest r, HttpServletResponse p, String view)
      throws ServletException, IOException {
    r.setAttribute(
        "pageTitle",
        switch (view) {
          case "home" -> "Tìm phòng trọ";
          case "detail" -> "Thông tin phòng";
          case "form" -> "Thông tin tin đăng";
          case "mine" -> "Tin của tôi";
          case "admin" -> "Quản trị";
          case "favorites" -> "Phòng đã lưu";
          default -> "Tài khoản";
        });
    r.getRequestDispatcher("/WEB-INF/views/" + view + ".jsp").forward(r, p);
  }

  public static void redirect(
      HttpServletRequest r, HttpServletResponse p, String path, String message) throws IOException {
    if (message != null) r.getSession().setAttribute("flash", message);
    p.sendRedirect(r.getContextPath() + path);
  }
}
