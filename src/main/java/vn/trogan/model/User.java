package vn.trogan.model;

public record User(long id, String name, String email, String phone, String role, boolean active) {
  public long getId() {
    return id;
  }

  public String getName() {
    return name;
  }

  public String getEmail() {
    return email;
  }

  public String getPhone() {
    return phone;
  }

  public String getRole() {
    return role;
  }

  public boolean isActive() {
    return active;
  }

  public boolean isAdmin() {
    return "ADMIN".equals(role);
  }
}
