package vn.trogan.dao;

import java.sql.*;
import java.util.*;
import vn.trogan.config.Database;
import vn.trogan.model.*;
import vn.trogan.service.Validation;

public class RoomDao {
  public static final int PAGE_SIZE = 6;
  private static final String SELECT =
      "SELECT r.id,r.owner_id,r.title,r.description,r.address,r.district_id,d.name"
          + " district,r.price,r.area,r.type,r.available,r.status,u.name"
          + " owner_name,u.phone,r.created_at FROM rooms r JOIN districts d ON d.id=r.district_id"
          + " JOIN users u ON u.id=r.owner_id ";

  private Room map(ResultSet r) throws SQLException {
    return new Room(
        r.getLong("id"),
        r.getLong("owner_id"),
        r.getString("title"),
        r.getString("description"),
        r.getString("address"),
        r.getLong("district_id"),
        r.getString("district"),
        r.getBigDecimal("price"),
        r.getBigDecimal("area"),
        r.getString("type"),
        r.getBoolean("available"),
        r.getString("status"),
        r.getString("owner_name"),
        r.getString("phone"),
        r.getString("created_at"));
  }

  private List<Room> query(String sql, List<?> params) throws SQLException {
    try (Connection c = Database.open();
        PreparedStatement s = c.prepareStatement(sql)) {
      bind(s, params);
      try (ResultSet r = s.executeQuery()) {
        List<Room> list = new ArrayList<>();
        while (r.next()) list.add(map(r));
        return list;
      }
    }
  }

  private void bind(PreparedStatement s, List<?> params) throws SQLException {
    for (int i = 0; i < params.size(); i++) s.setObject(i + 1, params.get(i));
  }

  public List<District> districts() throws SQLException {
    try (Connection c = Database.open();
        Statement s = c.createStatement();
        ResultSet r = s.executeQuery("SELECT id,name FROM districts ORDER BY id")) {
      List<District> list = new ArrayList<>();
      while (r.next()) list.add(new District(r.getLong(1), r.getString(2)));
      return list;
    }
  }

  private String where(Search f, List<Object> params) {
    StringBuilder sql = new StringBuilder(" WHERE r.status='APPROVED' AND u.active=TRUE");
    if (!f.q().isEmpty()) {
      sql.append(
          " AND (LOWER(r.title) LIKE ? ESCAPE '!' OR LOWER(r.address) LIKE ? ESCAPE '!' OR"
              + " LOWER(r.description) LIKE ? ESCAPE '!')");
      String pattern = "%" + Validation.escapeLike(f.q().toLowerCase(Locale.ROOT)) + "%";
      for (int i = 0; i < 3; i++) params.add(pattern);
    }
    if (f.district() > 0) {
      sql.append(" AND r.district_id=?");
      params.add(f.district());
    }
    if (f.min() != null) {
      sql.append(" AND r.price>=?");
      params.add(f.min());
    }
    if (f.max() != null) {
      sql.append(" AND r.price<=?");
      params.add(f.max());
    }
    if (f.area() != null) {
      sql.append(" AND r.area>=?");
      params.add(f.area());
    }
    if (!f.type().isEmpty()) {
      sql.append(" AND r.type=?");
      params.add(f.type());
    }
    return sql.toString();
  }

  public List<Room> search(Search f) throws SQLException {
    List<Object> params = new ArrayList<>();
    String where = where(f, params);
    String sort =
        switch (f.sort()) {
          case "price_asc" -> "r.price ASC,r.id DESC";
          case "price_desc" -> "r.price DESC,r.id DESC";
          default -> "r.id DESC";
        };
    params.add(PAGE_SIZE);
    params.add((f.page() - 1) * PAGE_SIZE);
    return query(SELECT + where + " ORDER BY " + sort + " LIMIT ? OFFSET ?", params);
  }

  public int count(Search f) throws SQLException {
    List<Object> params = new ArrayList<>();
    String where = where(f, params);
    try (Connection c = Database.open();
        PreparedStatement s =
            c.prepareStatement(
                "SELECT COUNT(*) FROM rooms r JOIN users u ON u.id=r.owner_id" + where)) {
      bind(s, params);
      try (ResultSet r = s.executeQuery()) {
        r.next();
        return r.getInt(1);
      }
    }
  }

  public Room find(long id) throws SQLException {
    List<Room> list = query(SELECT + " WHERE r.id=?", List.of(id));
    return list.isEmpty() ? null : list.get(0);
  }

  public boolean isPublic(Room room) throws SQLException {
    User owner = new UserDao().find(room.ownerId());
    return "APPROVED".equals(room.status()) && owner != null && owner.active();
  }

  public List<Room> owned(long owner) throws SQLException {
    return query(SELECT + " WHERE r.owner_id=? ORDER BY r.id DESC", List.of(owner));
  }

  public List<Room> admin(String q, String status) throws SQLException {
    String pattern = "%" + Validation.escapeLike(q.toLowerCase(Locale.ROOT)) + "%";
    List<Object> params = new ArrayList<>(List.of(pattern, pattern, pattern));
    String where =
        " WHERE (LOWER(r.title) LIKE ? ESCAPE '!' OR LOWER(r.address) LIKE ? ESCAPE '!' OR"
            + " LOWER(u.name) LIKE ? ESCAPE '!')";
    if (!status.isEmpty()) {
      where += " AND r.status=?";
      params.add(status);
    }
    return query(SELECT + where + " ORDER BY r.id DESC", params);
  }

  public long save(Room room, User actor) throws SQLException {
    String sql =
        room.id() == 0
            ? "INSERT INTO"
                  + " rooms(title,description,address,district_id,price,area,type,available,owner_id,status)"
                  + " VALUES(?,?,?,?,?,?,?,?,?,'PENDING')"
            : "UPDATE rooms SET"
                  + " title=?,description=?,address=?,district_id=?,price=?,area=?,type=?,available=?"
                  + (actor.isAdmin() ? "" : ",status='PENDING'")
                  + " WHERE id=?"
                + (actor.isAdmin() ? "" : " AND owner_id=?");
    try (Connection c = Database.open();
        PreparedStatement s = c.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {
      s.setString(1, room.title());
      s.setString(2, room.description());
      s.setString(3, room.address());
      s.setLong(4, room.districtId());
      s.setBigDecimal(5, room.price());
      s.setBigDecimal(6, room.area());
      s.setString(7, room.type());
      s.setBoolean(8, room.available());
      s.setLong(9, room.id() == 0 ? actor.id() : room.id());
      if (room.id() != 0 && !actor.isAdmin()) s.setLong(10, actor.id());
      if (s.executeUpdate() != 1)
        throw new IllegalArgumentException("Không tìm thấy tin thuộc quyền quản lý của bạn.");
      if (room.id() != 0) return room.id();
      try (ResultSet keys = s.getGeneratedKeys()) {
        keys.next();
        return keys.getLong(1);
      }
    }
  }

  public void delete(long id, User actor) throws SQLException {
    try (Connection c = Database.open();
        PreparedStatement s =
            c.prepareStatement(
                "DELETE FROM rooms WHERE id=?" + (actor.isAdmin() ? "" : " AND owner_id=?"))) {
      s.setLong(1, id);
      if (!actor.isAdmin()) s.setLong(2, actor.id());
      if (s.executeUpdate() != 1)
        throw new IllegalArgumentException("Tin không tồn tại hoặc bạn không có quyền xóa.");
    }
  }

  public void moderate(long id, String status) throws SQLException {
    try (Connection c = Database.open();
        PreparedStatement s = c.prepareStatement("UPDATE rooms SET status=? WHERE id=?")) {
      s.setString(1, status);
      s.setLong(2, id);
      if (s.executeUpdate() != 1) throw new IllegalArgumentException("Tin không tồn tại.");
    }
  }

  public Set<Long> favoriteIds(long user) throws SQLException {
    try (Connection c = Database.open();
        PreparedStatement s = c.prepareStatement("SELECT room_id FROM favorites WHERE user_id=?")) {
      s.setLong(1, user);
      try (ResultSet r = s.executeQuery()) {
        Set<Long> ids = new HashSet<>();
        while (r.next()) ids.add(r.getLong(1));
        return ids;
      }
    }
  }

  public List<Room> favorites(long user) throws SQLException {
    return query(
        SELECT
            + " JOIN favorites f ON f.room_id=r.id WHERE f.user_id=? AND r.status='APPROVED' AND"
            + " u.active=TRUE ORDER BY f.created_at DESC",
        List.of(user));
  }

  public void favorite(long user, long room, boolean save) throws SQLException {
    if (save) {
      Room target = find(room);
      if (target == null || !isPublic(target))
        throw new IllegalArgumentException("Chỉ có thể lưu các tin đã được duyệt.");
    }
    String sql =
        save
            ? "INSERT INTO favorites(user_id,room_id) SELECT ?,r.id FROM rooms r JOIN users u ON"
                  + " u.id=r.owner_id WHERE r.id=? AND r.status='APPROVED' AND u.active=TRUE AND"
                  + " NOT EXISTS (SELECT 1 FROM favorites WHERE user_id=? AND room_id=?)"
            : "DELETE FROM favorites WHERE user_id=? AND room_id=?";
    try (Connection c = Database.open();
        PreparedStatement s = c.prepareStatement(sql)) {
      s.setLong(1, user);
      s.setLong(2, room);
      if (save) {
        s.setLong(3, user);
        s.setLong(4, room);
      }
      s.executeUpdate();
    }
  }
}
