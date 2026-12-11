package vn.trogan.web;

import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.sql.SQLException;
import java.util.Set;
import vn.trogan.dao.*;
import vn.trogan.service.Validation;

public class AdminServlet extends HttpServlet {
  private final RoomDao rooms = new RoomDao();
  private final UserDao users = new UserDao();

  protected void doGet(HttpServletRequest r, HttpServletResponse p)
      throws ServletException, IOException {
    try {
      String path = r.getPathInfo();
      if (!Set.of("/rooms", "/users").contains(path == null ? "" : path)) {
        p.sendError(404);
        return;
      }
      String q = Validation.text(r, "q", 0, 100, "Từ khóa");
      r.setAttribute("tab", path.equals("/users") ? "users" : "rooms");
      if (path.equals("/users")) r.setAttribute("users", users.all(q));
      else {
        String status = Validation.text(r, "status", 0, 20, "Trạng thái");
        if (!Set.of("", "PENDING", "APPROVED", "REJECTED", "HIDDEN").contains(status))
          throw new IllegalArgumentException("Trạng thái không hợp lệ.");
        r.setAttribute("rooms", rooms.admin(q, status));
      }
      Web.view(r, p, "admin");
    } catch (IllegalArgumentException e) {
      p.sendError(400);
    } catch (SQLException e) {
      throw new ServletException(e);
    }
  }

  protected void doPost(HttpServletRequest r, HttpServletResponse p)
      throws ServletException, IOException {
    try {
      switch (r.getPathInfo() == null ? "" : r.getPathInfo()) {
        case "/moderate" -> {
          String status = r.getParameter("status");
          if (!Set.of("APPROVED", "REJECTED", "HIDDEN").contains(status == null ? "" : status))
            throw new IllegalArgumentException("Trạng thái không hợp lệ.");
          rooms.moderate(Validation.id(r), status);
          Web.redirect(r, p, "/admin/rooms", "Đã cập nhật trạng thái tin.");
        }
        case "/access" -> {
          String role = r.getParameter("role");
          if (!Set.of("USER", "ADMIN").contains(role == null ? "" : role))
            throw new IllegalArgumentException("Vai trò không hợp lệ.");
          users.updateAccess(
              Web.user(r).id(), Validation.id(r), role, "on".equals(r.getParameter("active")));
          Web.redirect(r, p, "/admin/users", "Đã cập nhật tài khoản.");
        }
        default -> p.sendError(404);
      }
    } catch (IllegalArgumentException e) {
      r.setAttribute("error", e.getMessage());
      p.setStatus(400);
      Web.view(r, p, "error");
    } catch (SQLException e) {
      throw new ServletException(e);
    }
  }
}
