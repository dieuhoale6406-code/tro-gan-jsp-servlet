package vn.trogan.web;

import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.sql.SQLException;
import vn.trogan.dao.UserDao;
import vn.trogan.model.User;
import vn.trogan.service.Validation;

public class AuthServlet extends HttpServlet {
  private final UserDao users = new UserDao();

  protected void doGet(HttpServletRequest r, HttpServletResponse p)
      throws ServletException, IOException {
    if (r.getServletPath().equals("/logout")) {
      p.sendError(405);
      return;
    }
    if (Web.user(r) != null) {
      Web.redirect(r, p, "/rooms", null);
      return;
    }
    Web.view(r, p, r.getServletPath().equals("/register") ? "register" : "login");
  }

  protected void doPost(HttpServletRequest r, HttpServletResponse p)
      throws ServletException, IOException {
    String path = r.getServletPath();
    if (path.equals("/logout")) {
      r.getSession().invalidate();
      Web.redirect(r, p, "/rooms", null);
      return;
    }
    try {
      if (path.equals("/register")) {
        users.register(
            Validation.text(r, "name", 2, 80, "Họ tên"),
            Validation.email(r),
            Validation.phone(r),
            Validation.password(r));
        Web.redirect(r, p, "/login", "Đăng ký thành công. Bạn có thể đăng nhập ngay.");
        return;
      }
      // Session-scoped cooldown keeps accidental repeated submissions from becoming unlimited
      // password guesses.
      HttpSession session = r.getSession();
      Long blocked = (Long) session.getAttribute("loginBlockedUntil");
      if (blocked != null && blocked > System.currentTimeMillis()) {
        p.setStatus(429);
        r.setAttribute("error", "Bạn đã thử quá nhiều lần. Vui lòng chờ một phút.");
        Web.view(r, p, "login");
        return;
      }
      String email = Validation.email(r), password = r.getParameter("password");
      if (password == null || password.isEmpty() || password.length() > 128)
        throw new IllegalArgumentException("Mật khẩu không hợp lệ.");
      User user = users.authenticate(email, password);
      if (user == null) {
        int attempts =
            session.getAttribute("loginAttempts") == null
                ? 1
                : (int) session.getAttribute("loginAttempts") + 1;
        session.setAttribute("loginAttempts", attempts);
        if (attempts >= 5) {
          session.setAttribute("loginBlockedUntil", System.currentTimeMillis() + 60000);
          session.setAttribute("loginAttempts", 0);
        }
        throw new IllegalArgumentException(
            "Email hoặc mật khẩu không đúng, hoặc tài khoản đã bị khóa.");
      }
      session.invalidate();
      r.getSession(true).setAttribute("userId", user.id());
      Web.redirect(r, p, user.isAdmin() ? "/admin/rooms" : "/rooms", "Đăng nhập thành công.");
    } catch (IllegalArgumentException e) {
      r.setAttribute("error", e.getMessage());
      p.setStatus(400);
      Web.view(r, p, path.equals("/register") ? "register" : "login");
    } catch (SQLException e) {
      if (e.getSQLState() != null && e.getSQLState().startsWith("23")) {
        r.setAttribute("error", "Email đã được sử dụng.");
        p.setStatus(400);
        Web.view(r, p, "register");
      } else throw new ServletException(e);
    }
  }
}
