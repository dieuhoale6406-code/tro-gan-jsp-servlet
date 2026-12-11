package vn.trogan.dao;

import java.sql.*;
import java.util.*;
import vn.trogan.config.Database;
import vn.trogan.model.User;
import vn.trogan.security.Passwords;
import vn.trogan.service.Validation;

public class UserDao {
  private User map(ResultSet r) throws SQLException {
    return new User(
        r.getLong("id"),
        r.getString("name"),
        r.getString("email"),
        r.getString("phone"),
        r.getString("role"),
        r.getBoolean("active"));
  }

  public User find(long id) throws SQLException {
    try (Connection c = Database.open();
        PreparedStatement s =
            c.prepareStatement("SELECT id,name,email,phone,role,active FROM users WHERE id=?")) {
      s.setLong(1, id);
      try (ResultSet r = s.executeQuery()) {
        return r.next() ? map(r) : null;
      }
    }
  }

  public User authenticate(String email, String password) throws SQLException {
    try (Connection c = Database.open();
        PreparedStatement s =
            c.prepareStatement(
                "SELECT id,name,email,phone,role,active,password_hash FROM users WHERE email=?")) {
      s.setString(1, email);
      try (ResultSet r = s.executeQuery()) {
        if (!r.next()) {
          Passwords.matches(password, DUMMY_HASH);
          return null;
        }
        return Passwords.matches(password, r.getString("password_hash")) && r.getBoolean("active")
            ? map(r)
            : null;
      }
    }
  }

  private static final String DUMMY_HASH = Passwords.hash("timing-placeholder");

  public void register(String name, String email, String phone, String password)
      throws SQLException {
    try (Connection c = Database.open();
        PreparedStatement s =
            c.prepareStatement(
                "INSERT INTO users(name,email,phone,password_hash,role,active)"
                    + " VALUES(?,?,?,?,'USER',TRUE)")) {
      s.setString(1, name);
      s.setString(2, email);
      s.setString(3, phone);
      s.setString(4, Passwords.hash(password));
      s.executeUpdate();
    }
  }

  public List<User> all(String query) throws SQLException {
    try (Connection c = Database.open();
        PreparedStatement s =
            c.prepareStatement(
                "SELECT id,name,email,phone,role,active FROM users WHERE LOWER(name) LIKE ? ESCAPE"
                    + " '!' OR LOWER(email) LIKE ? ESCAPE '!' OR phone LIKE ? ESCAPE '!'"
                    + " ORDER BY id DESC")) {
      String pattern = "%" + Validation.escapeLike(query.toLowerCase(Locale.ROOT)) + "%";
      s.setString(1, pattern);
      s.setString(2, pattern);
      s.setString(3, pattern);
      try (ResultSet r = s.executeQuery()) {
        List<User> list = new ArrayList<>();
        while (r.next()) list.add(map(r));
        return list;
      }
    }
  }

  public void updateAccess(long actor, long id, String role, boolean active) throws SQLException {
    try (Connection c = Database.open()) {
      c.setAutoCommit(false);
      try {
        // Lock administrators in a stable order so concurrent demotions cannot remove the last
        // administrator.
        try (PreparedStatement s =
                c.prepareStatement(
                    "SELECT id FROM users WHERE role='ADMIN' ORDER BY id FOR UPDATE");
            ResultSet ignored = s.executeQuery()) {
          while (ignored.next()) {}
        }
        if (actor == id)
          throw new IllegalArgumentException(
              "Không thể tự thay đổi quyền hoặc khóa tài khoản đang đăng nhập.");
        try (PreparedStatement s =
            c.prepareStatement("UPDATE users SET role=?,active=? WHERE id=?")) {
          s.setString(1, role);
          s.setBoolean(2, active);
          s.setLong(3, id);
          if (s.executeUpdate() != 1)
            throw new IllegalArgumentException("Tài khoản không tồn tại.");
        }
        try (Statement s = c.createStatement();
            ResultSet r =
                s.executeQuery("SELECT COUNT(*) FROM users WHERE role='ADMIN' AND active=TRUE")) {
          r.next();
          if (r.getInt(1) == 0)
            throw new IllegalArgumentException("Hệ thống phải có ít nhất một admin hoạt động.");
        }
        c.commit();
      } catch (SQLException | RuntimeException e) {
        c.rollback();
        throw e;
      }
    }
  }
}
