package vn.trogan.config;

import java.sql.*;

public final class Database {
  private Database() {}

  public static String setting(String key, String fallback) {
    return System.getProperty(key, System.getenv().getOrDefault(key, fallback));
  }

  public static Connection open() throws SQLException {
    // Tomcat isolates WEB-INF/lib; explicitly load the driver with the web application's class
    // loader.
    try {
      Class.forName(setting("DB_DRIVER", "com.mysql.cj.jdbc.Driver"));
    } catch (ClassNotFoundException e) {
      throw new SQLException("JDBC driver is missing from WEB-INF/lib", e);
    }
    return DriverManager.getConnection(
        setting(
            "DB_URL",
            "jdbc:mysql://localhost:3306/tro_gan?useUnicode=true&characterEncoding=UTF-8&serverTimezone=Asia/Ho_Chi_Minh"),
        setting("DB_USER", "trogan"),
        setting("DB_PASSWORD", ""));
  }
}
