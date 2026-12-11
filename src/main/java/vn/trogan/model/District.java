package vn.trogan.model;

public record District(long id, String name) {
  public long getId() {
    return id;
  }

  public String getName() {
    return name;
  }
}
