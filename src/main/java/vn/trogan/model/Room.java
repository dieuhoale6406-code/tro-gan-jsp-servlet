package vn.trogan.model;

import java.math.BigDecimal;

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

  public BigDecimal getArea() {
    return area;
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

  public String getStatusLabel() {
    return switch (status) {
      case "APPROVED" -> "Đã duyệt";
      case "REJECTED" -> "Từ chối";
      case "HIDDEN" -> "Đã ẩn";
      default -> "Chờ duyệt";
    };
  }
}
