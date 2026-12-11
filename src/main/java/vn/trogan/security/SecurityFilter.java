package vn.trogan.security;

import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import vn.trogan.dao.UserDao;
import vn.trogan.model.User;

public class SecurityFilter implements Filter {
  public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
      throws IOException, ServletException {
    HttpServletRequest r = (HttpServletRequest) request;
    HttpServletResponse p = (HttpServletResponse) response;
    r.setCharacterEncoding("UTF-8");
    p.setCharacterEncoding("UTF-8");
    p.setHeader("X-Content-Type-Options", "nosniff");
    p.setHeader("X-Frame-Options", "DENY");
    p.setHeader("Referrer-Policy", "same-origin");
    p.setHeader(
        "Content-Security-Policy",
        "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self'; object-src"
            + " 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'");
    String path = r.getServletPath();
    if (path.startsWith("/assets/")) {
      chain.doFilter(r, p);
      return;
    }
    p.setHeader("Cache-Control", "no-store");
    HttpSession session = r.getSession();
    if (session.getAttribute("csrf") == null) {
      byte[] bytes = new byte[32];
      new SecureRandom().nextBytes(bytes);
      session.setAttribute("csrf", Base64.getUrlEncoder().withoutPadding().encodeToString(bytes));
    }
    try {
      User user = null;
      Long id = (Long) session.getAttribute("userId");
      if (id != null) {
        user = new UserDao().find(id);
        if (user == null || !user.active()) {
          session.removeAttribute("userId");
          user = null;
        }
      }
      r.setAttribute("currentUser", user);
      boolean adminPath = path.equals("/admin") || path.startsWith("/admin/");
      boolean protectedPath =
          path.equals("/account")
              || path.startsWith("/account/")
              || adminPath
              || path.equals("/logout");
      if (protectedPath && user == null) {
        p.sendRedirect(r.getContextPath() + "/login");
        return;
      }
      if (adminPath && !user.isAdmin()) {
        p.sendError(403);
        return;
      }
      if ("POST".equals(r.getMethod())) {
        String supplied = r.getParameter("csrf");
        if (supplied == null
            || !MessageDigest.isEqual(
                supplied.getBytes(StandardCharsets.UTF_8),
                session.getAttribute("csrf").toString().getBytes(StandardCharsets.UTF_8))) {
          p.sendError(403);
          return;
        }
      }
      Object flash = session.getAttribute("flash");
      if (flash != null) {
        r.setAttribute("flash", flash);
        session.removeAttribute("flash");
      }
      chain.doFilter(r, p);
    } catch (ServletException e) {
      if (isDatabaseError(e)) {
        r.getServletContext().log("Database request failed", e);
        p.sendError(503);
      } else {
        throw e;
      }
    } catch (java.sql.SQLException e) {
      r.getServletContext().log("Database request failed", e);
      p.sendError(503);
    } catch (SecurityException e) {
      p.sendError(403);
    }
  }

  public static boolean isDatabaseError(Throwable t) {
    for (Throwable cur = t; cur != null; cur = cur.getCause()) {
      if (cur instanceof java.sql.SQLException) return true;
    }
    return false;
  }
}
