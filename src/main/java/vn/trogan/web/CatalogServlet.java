package vn.trogan.web;

import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.sql.SQLException;
import vn.trogan.dao.RoomDao;
import vn.trogan.model.*;
import vn.trogan.service.Validation;

public class CatalogServlet extends HttpServlet {
  private final RoomDao rooms = new RoomDao();

  protected void doGet(HttpServletRequest r, HttpServletResponse p)
      throws ServletException, IOException {
    try {
      if (r.getServletPath().equals("/room")) {
        Room room = rooms.find(Validation.id(r));
        User user = Web.user(r);
        if (room == null
            || (!rooms.isPublic(room)
                && (user == null || (!user.isAdmin() && user.id() != room.ownerId())))) {
          p.sendError(404);
          return;
        }
        r.setAttribute("room", room);
        if (user != null) r.setAttribute("saved", rooms.favoriteIds(user.id()).contains(room.id()));
        Web.view(r, p, "detail");
        return;
      }
      Search search = Search.from(r);
      int total = rooms.count(search);
      int pages = Math.max(1, (total + RoomDao.PAGE_SIZE - 1) / RoomDao.PAGE_SIZE);
      Search effective = search.page() > pages ? search.withPage(pages) : search;
      r.setAttribute("rooms", rooms.search(effective));
      r.setAttribute("total", total);
      r.setAttribute("pages", pages);
      r.setAttribute("page", effective.page());
      r.setAttribute("districts", rooms.districts());
      Web.view(r, p, "home");
    } catch (IllegalArgumentException e) {
      r.setAttribute("error", e.getMessage());
      p.sendError(400);
    } catch (SQLException e) {
      throw new ServletException(e);
    }
  }
}
