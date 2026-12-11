package vn.trogan;

import static org.junit.jupiter.api.Assertions.*;

import jakarta.servlet.ServletException;
import java.math.BigDecimal;
import java.sql.SQLException;
import org.junit.jupiter.api.Test;
import vn.trogan.model.Room;
import vn.trogan.security.SecurityFilter;
import vn.trogan.service.Validation;

class FormattingAndValidationTest {
  private static Room sampleRoom(long id, String type, String price, String area, String createdAt) {
    return new Room(
        id,
        2,
        "Phòng mẫu kiểm thử",
        "Mô tả phòng kiểm thử đủ hai mươi ký tự.",
        "120 Nguyễn Lương Bằng",
        1,
        "Liên Chiểu",
        new BigDecimal(price),
        new BigDecimal(area),
        type,
        true,
        "APPROVED",
        "Người đăng An",
        "0900000002",
        createdAt);
  }

  @Test
  void priceAndAreaInputsStripUnnecessaryDecimalZeros() {
    Room whole = sampleRoom(1, "Phòng trọ", "2400000.00", "24.00", "2026-12-11 19:14:36");
    assertEquals("2400000", whole.getPriceInput());
    assertEquals("24", whole.getAreaInput());

    Room halfArea = sampleRoom(2, "Phòng trọ", "2100000.00", "24.50", "2026-12-11 19:14:36.0");
    assertEquals("24.5", halfArea.getAreaInput());
  }

  @Test
  void createdAtFormatsInVietnameseDateTime() {
    Room r1 = sampleRoom(1, "Phòng trọ", "2400000", "24", "2026-12-11 19:14:36");
    assertEquals("11/12/2026 19:14", r1.getCreatedAtFormatted());

    Room r2 = sampleRoom(2, "Phòng trọ", "2400000", "24", "2026-12-11 08:05:12.0");
    assertEquals("11/12/2026 08:05", r2.getCreatedAtFormatted());
  }

  @Test
  void roomImagePathMapsSeedRoomsAndFallsBackByType() {
    assertEquals("/assets/rooms/room-1.jpg", sampleRoom(1, "Phòng trọ", "2400000", "24", "").getImagePath());
    assertEquals("/assets/rooms/room-5.jpg", sampleRoom(5, "Căn hộ mini", "4500000", "38", "").getImagePath());
    assertEquals("/assets/rooms/room-3.jpg", sampleRoom(25, "Căn hộ mini", "3500000", "30", "").getImagePath());
    assertEquals("/assets/rooms/room-6.jpg", sampleRoom(26, "Ở ghép", "1200000", "28", "").getImagePath());
    assertEquals("/assets/rooms/room-1.jpg", sampleRoom(27, "Phòng trọ", "2200000", "22", "").getImagePath());
  }

  @Test
  void likeWildcardsAreEscaped() {
    assertEquals("!%", Validation.escapeLike("%"));
    assertEquals("!_", Validation.escapeLike("_"));
    assertEquals("a!!b!%c!_d", Validation.escapeLike("a!b%c_d"));
  }

  @Test
  void securityFilterDetectsWrappedSqlException() {
    assertTrue(SecurityFilter.isDatabaseError(new SQLException("db down")));
    assertTrue(SecurityFilter.isDatabaseError(new ServletException(new SQLException("wrapped"))));
    assertFalse(SecurityFilter.isDatabaseError(new ServletException(new IllegalStateException("other"))));
  }
}
