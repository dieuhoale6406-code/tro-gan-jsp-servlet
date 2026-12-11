package vn.trogan.service;

import java.sql.SQLException;
import vn.trogan.dao.RoomDao;
import vn.trogan.model.*;

public class RoomService {
  private final RoomDao rooms = new RoomDao();

  public Room editable(long id, User actor) throws SQLException {
    Room room = rooms.find(id);
    if (room == null) throw new IllegalArgumentException("Tin không tồn tại.");
    if (room.ownerId() != actor.id() && !actor.isAdmin())
      throw new SecurityException("Bạn không có quyền thay đổi tin này.");
    return room;
  }

  public long save(Room room, User actor) throws SQLException {
    if (room.id() != 0) editable(room.id(), actor);
    if (rooms.districts().stream().noneMatch(d -> d.id() == room.districtId()))
      throw new IllegalArgumentException("Khu vực không tồn tại.");
    return rooms.save(room, actor);
  }
}
