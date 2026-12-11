package vn.trogan.model;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

public record Room(
    long id,
    long ownerId,
    String title,
    String description,
    String address,
    long districtId,
    String district,
    BigDecimal price,
    BigDecimal area,
    String type,
    boolean available,
    String status,
    String ownerName,
    String phone,
    String createdAt) {
  private static final DateTimeFormatter SQL_DATETIME =
      DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");
  private static final DateTimeFormatter VN_DATETIME =
      DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm");

  public long getId() {
    return id;
  }

  public long getOwnerId() {
    return ownerId;
  }

  public String getTitle() {
    return title;
  }

  public String getDescription() {
    return description;
  }

  public String getAddress() {
    return address;
  }

  public long getDistrictId() {
    return districtId;
  }

  public String getDistrict() {
    return district;
  }

  public BigDecimal getPrice() {
    return price;
  }

  public String getPriceInput() {
    return price == null ? "" : price.stripTrailingZeros().toPlainString();
  }

  public BigDecimal getArea() {
    return area;
  }

  public String getAreaInput() {
    return area == null ? "" : area.stripTrailingZeros().toPlainString();
  }

  public String getType() {
    return type;
  }

  public boolean isAvailable() {
    return available;
  }

  public String getStatus() {
    return status;
  }

  public String getOwnerName() {
    return ownerName;
  }

  public String getPhone() {
    return phone;
  }

  public String getCreatedAt() {
    return createdAt;
  }

  public String getCreatedAtFormatted() {
    if (createdAt == null || createdAt.isBlank()) return "";
    String clean = createdAt.trim();
    int dot = clean.indexOf('.');
    if (dot > 0) clean = clean.substring(0, dot);
    try {
      return LocalDateTime.parse(clean, SQL_DATETIME).format(VN_DATETIME);
    } catch (RuntimeException e) {
      return clean;
    }
  }

  public String getImagePath() {
    if (id >= 1 && id <= 9) return "/assets/rooms/room-" + id + ".jpg";
    if ("Căn hộ mini".equals(type)) return "/assets/rooms/room-3.jpg";
    if ("Ở ghép".equals(type)) return "/assets/rooms/room-6.jpg";
    return "/assets/rooms/room-1.jpg";
  }

  public String getStatusLabel() {
    return switch (status) {
      case "APPROVED" -> "Đã duyệt";
      case "REJECTED" -> "Từ chối";
      case "HIDDEN" -> "Đã ẩn";
      default -> "Chờ duyệt";
    };
  }

  public String getStatusCssClass() {
    return switch (status) {
      case "APPROVED" -> "status-approved";
      case "REJECTED" -> "status-rejected";
      case "HIDDEN" -> "status-hidden";
      default -> "status-pending";
    };
  }
}
