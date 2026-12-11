package vn.trogan.web;

import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.sql.SQLException;
import vn.trogan.dao.RoomDao;
import vn.trogan.model.*;
import vn.trogan.service.*;

public class AccountServlet extends HttpServlet {
  private final RoomDao rooms = new RoomDao();
  private final RoomService service = new RoomService();

  protected void doGet(HttpServletRequest r, HttpServletResponse p)
      throws ServletException, IOException {
    try {
      switch (r.getPathInfo() == null ? "" : r.getPathInfo()) {
        case "/rooms" -> {
          r.setAttribute("rooms", rooms.owned(Web.user(r).id()));
          Web.view(r, p, "mine");
        }
        case "/new" -> form(r, p, null);
        case "/edit" -> {
          Room editable = service.editable(Validation.id(r), Web.user(r));
          User actor = Web.user(r);
          r.setAttribute(
              "adminFlow",
              actor.isAdmin()
                  && (editable.ownerId() != actor.id() || "admin".equals(r.getParameter("from"))));
          form(r, p, editable);
        }
        case "/favorites" -> {
          r.setAttribute("rooms", rooms.favorites(Web.user(r).id()));
          Web.view(r, p, "favorites");
        }
        default -> p.sendError(404);
      }
    } catch (IllegalArgumentException e) {
      p.sendError(404);
    } catch (SQLException e) {
      throw new ServletException(e);
    }
  }

  private void form(HttpServletRequest r, HttpServletResponse p, Room room)
      throws SQLException, ServletException, IOException {
    if (room != null) r.setAttribute("room", room);
    r.setAttribute("districts", rooms.districts());
    Web.view(r, p, "form");
  }

  protected void doPost(HttpServletRequest r, HttpServletResponse p)
      throws ServletException, IOException {
    String action = r.getPathInfo() == null ? "" : r.getPathInfo();
    try {
      switch (action) {
        case "/save" -> {
          String raw = r.getParameter("id");
          long id = raw == null || raw.isEmpty() ? 0 : Validation.id(r);
          User actor = Web.user(r);
          boolean adminFlow =
              actor.isAdmin()
                  && (id != 0
                      && ("admin".equals(r.getParameter("from"))
                          || rooms.find(id) != null && rooms.find(id).ownerId() != actor.id()));
          service.save(Validation.room(r, id, actor.id()), actor);
          if (adminFlow) {
            Web.redirect(r, p, "/admin/rooms", "Đã cập nhật tin đăng.");
          } else {
            Web.redirect(
                r,
                p,
                "/account/rooms",
                "Đã lưu tin. Nội dung cần được admin duyệt trước khi hiển thị công khai.");
          }
        }
        case "/delete" -> {
          User actor = Web.user(r);
          rooms.delete(Validation.id(r), actor);
          String target =
              actor.isAdmin() && "admin".equals(r.getParameter("from"))
                  ? "/admin/rooms"
                  : "/account/rooms";
          Web.redirect(r, p, target, "Đã xóa tin đăng.");
        }
        case "/favorite" -> {
          long id = Validation.id(r);
          String op = r.getParameter("operation");
          if (!java.util.Set.of("save", "remove").contains(op == null ? "" : op))
            throw new IllegalArgumentException("Thao tác không hợp lệ.");
          rooms.favorite(Web.user(r).id(), id, "save".equals(op));
          Web.redirect(r, p, "/account/favorites", "Đã cập nhật danh sách phòng lưu.");
        }
        default -> p.sendError(404);
      }
    } catch (IllegalArgumentException e) {
      r.setAttribute("error", e.getMessage());
      p.setStatus(400);
      if (action.equals("/save")) {
        try {
          r.setAttribute("submitted", true);
          r.setAttribute(
              "adminFlow",
              Web.user(r).isAdmin() && "admin".equals(r.getParameter("from")));
          form(r, p, null);
        } catch (SQLException ex) {
          throw new ServletException(ex);
        }
      } else Web.view(r, p, "error");
    } catch (SQLException e) {
      throw new ServletException(e);
    }
  }
}
