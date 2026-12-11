package vn.trogan;

import static org.junit.jupiter.api.Assertions.*;

import java.net.*;
import java.net.http.*;
import java.util.*;
import java.util.regex.Pattern;
import org.junit.jupiter.api.*;
import vn.trogan.dao.*;
import vn.trogan.security.Passwords;

@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class ApplicationTest {
  static TestServer server;
  static HttpClient guest, an, binh, admin;

  static HttpClient client() {
    return HttpClient.newBuilder()
        .cookieHandler(new CookieManager(null, CookiePolicy.ACCEPT_ALL))
        .build();
  }

  static HttpResponse<String> get(HttpClient c, String path) throws Exception {
    return c.send(
        HttpRequest.newBuilder(URI.create(server.url + path)).GET().build(),
        HttpResponse.BodyHandlers.ofString());
  }

  static String token(HttpClient c) throws Exception {
    String html = get(c, "/login").body();
    var m = Pattern.compile("name=\"csrf\" value=\"([^\"]+)\"").matcher(html);
    assertTrue(m.find(), html);
    return m.group(1);
  }

  static HttpResponse<String> post(HttpClient c, String path, Map<String, String> fields)
      throws Exception {
    String body =
        fields.entrySet().stream()
            .map(
                e ->
                    URLEncoder.encode(e.getKey(), java.nio.charset.StandardCharsets.UTF_8)
                        + "="
                        + URLEncoder.encode(e.getValue(), java.nio.charset.StandardCharsets.UTF_8))
            .collect(java.util.stream.Collectors.joining("&"));
    return c.send(
        HttpRequest.newBuilder(URI.create(server.url + path))
            .header("Content-Type", "application/x-www-form-urlencoded")
            .POST(HttpRequest.BodyPublishers.ofString(body))
            .build(),
        HttpResponse.BodyHandlers.ofString());
  }

  static HttpClient login(String email, String password) throws Exception {
    var c = client();
    assertEquals(
        302,
        post(c, "/login", Map.of("csrf", token(c), "email", email, "password", password))
            .statusCode());
    return c;
  }

  static String authToken(HttpClient c) throws Exception {
    String html = get(c, "/rooms").body();
    var m = Pattern.compile("name=\"csrf\" value=\"([^\"]+)\"").matcher(html);
    assertTrue(m.find(), html);
    return m.group(1);
  }

  @BeforeAll
  static void start() throws Exception {
    server = new TestServer(0);
    guest = client();
    an = login("an@trogan.local", "User@123");
    binh = login("binh@trogan.local", "User@123");
    admin = login("admin@trogan.local", "Admin@123");
  }

  @AfterAll
  static void stop() throws Exception {
    if (server != null) server.close();
  }

  @Test
  @Order(1)
  void catalogFiltersPaginationAndJspRendering() throws Exception {
    var home = get(guest, "/rooms");
    assertEquals(200, home.statusCode(), home.body());
    assertTrue(home.body().contains("8 kết quả"), home.body());
    assertTrue(home.body().contains("Phòng đang được đăng"), home.body());
    assertFalse(home.body().contains("Phòng mẫu đang chờ admin duyệt"));
    var filter =
        get(
            guest,
            "/rooms?district=1&min=2200000&max=2500000&area=20&type="
                + URLEncoder.encode("Phòng trọ", java.nio.charset.StandardCharsets.UTF_8));
    assertEquals(200, filter.statusCode(), filter.body());
    assertTrue(filter.body().contains("1 kết quả"));
    assertTrue(get(guest, "/rooms?page=2").body().contains("Phòng có gác gần Đại học Bách khoa"));
    assertEquals(400, get(guest, "/rooms?min=9&max=1").statusCode());
    assertEquals(200, get(guest, "/room?id=1").statusCode());
    assertEquals(404, get(guest, "/room?id=9").statusCode());
  }

  @Test
  @Order(2)
  void roleAndCsrfGuards() throws Exception {
    assertEquals(302, get(guest, "/account/new").statusCode());
    assertEquals(302, get(guest, "/admin/users").statusCode());
    assertEquals(403, get(an, "/admin/users").statusCode());
    assertEquals(403, post(an, "/account/delete", Map.of("id", "1")).statusCode());
    assertEquals(403, get(binh, "/account/edit?id=1").statusCode());
    assertEquals(
        400,
        post(binh, "/account/delete", Map.of("id", "1", "csrf", authToken(binh))).statusCode());
    assertNotNull(new RoomDao().find(1));
    assertEquals(405, get(an, "/logout").statusCode());
    assertTrue(
        get(guest, "/rooms")
            .headers()
            .firstValue("Content-Security-Policy")
            .orElse("")
            .contains("form-action 'self'"));
  }

  @Test
  @Order(3)
  void registerValidationDuplicateAndRoleCannotBeInjected() throws Exception {
    String csrf = token(guest);
    Map<String, String> fields =
        new HashMap<>(
            Map.of(
                "csrf",
                csrf,
                "name",
                "Người kiểm thử",
                "email",
                "test@trogan.local",
                "phone",
                "0900000099",
                "password",
                "Test@123",
                "confirm",
                "Test@123",
                "role",
                "ADMIN"));
    assertEquals(302, post(guest, "/register", fields).statusCode());
    assertFalse(new UserDao().authenticate("test@trogan.local", "Test@123").isAdmin());
    assertEquals(400, post(guest, "/register", fields).statusCode());
    fields.put("phone", "bad");
    assertEquals(400, post(guest, "/register", fields).statusCode());
    assertEquals(200, get(guest, "/register").statusCode());
    assertEquals(
        400,
        post(guest, "/login", Map.of("csrf", csrf, "email", "an@trogan.local", "password", "wrong"))
            .statusCode());
  }

  static Map<String, String> roomFields(HttpClient c) throws Exception {
    return new HashMap<>(
        Map.of(
            "csrf",
            authToken(c),
            "title",
            "Phòng kiểm thử <script>alert(1)</script>",
            "description",
            "Phòng kiểm thử có vệ sinh riêng và bếp. Dữ liệu cho quy trình CRUD.",
            "districtId",
            "1",
            "address",
            "99 Đường Kiểm Thử",
            "price",
            "2500000",
            "area",
            "25",
            "type",
            "Phòng trọ",
            "available",
            "on"));
  }

  @Test
  @Order(4)
  void roomCrudModerationEscapingAndOwnership() throws Exception {
    var fields = roomFields(an);
    assertEquals(200, get(an, "/account/new").statusCode());
    assertEquals(302, post(an, "/account/save", fields).statusCode());
    long id = new RoomDao().owned(2).get(0).id();
    assertEquals("PENDING", new RoomDao().find(id).status());
    assertEquals(404, get(guest, "/room?id=" + id).statusCode());
    var detail = get(an, "/room?id=" + id);
    assertEquals(200, detail.statusCode(), detail.body());
    assertTrue(detail.body().contains("&lt;script&gt;"));
    assertFalse(detail.body().contains("<script>alert"));
    assertEquals(403, get(binh, "/account/edit?id=" + id).statusCode());
    assertEquals(
        302,
        post(
                admin,
                "/admin/moderate",
                Map.of("csrf", authToken(admin), "id", "" + id, "status", "APPROVED"))
            .statusCode());
    assertEquals(200, get(guest, "/room?id=" + id).statusCode());
    fields.put("id", "" + id);
    fields.put("title", "Phòng kiểm thử đã cập nhật");
    assertEquals(200, get(an, "/account/edit?id=" + id).statusCode());
    assertEquals(302, post(an, "/account/save", fields).statusCode());
    assertEquals("PENDING", new RoomDao().find(id).status());
    assertEquals(
        302,
        post(an, "/account/delete", Map.of("csrf", authToken(an), "id", "" + id)).statusCode());
    assertNull(new RoomDao().find(id));
  }

  @Test
  @Order(5)
  void invalidRoomPreservesValuesAndRejectsUnknownDistrict() throws Exception {
    var fields = roomFields(an);
    fields.put("price", "-1");
    var response = post(an, "/account/save", fields);
    assertEquals(400, response.statusCode(), response.body());
    assertTrue(response.body().contains("99 Đường Kiểm Thử"));
    fields.put("price", "2500000");
    fields.put("districtId", "999");
    assertEquals(400, post(an, "/account/save", fields).statusCode());
  }

  @Test
  @Order(6)
  void favoritesAreIdempotentAndPrivate() throws Exception {
    var fields = Map.of("csrf", authToken(binh), "id", "2", "operation", "save");
    assertEquals(302, post(binh, "/account/favorite", fields).statusCode());
    assertEquals(302, post(binh, "/account/favorite", fields).statusCode());
    assertTrue(new RoomDao().favoriteIds(3).contains(2L));
    assertFalse(new RoomDao().favoriteIds(2).contains(2L));
    assertEquals(200, get(binh, "/account/favorites").statusCode());
    assertEquals(
        302,
        post(
                binh,
                "/account/favorite",
                Map.of("csrf", authToken(binh), "id", "2", "operation", "remove"))
            .statusCode());
    assertFalse(new RoomDao().favoriteIds(3).contains(2L));
  }

  @Test
  @Order(7)
  void adminPagesAccountLockAndFreshRoleCheck() throws Exception {
    assertEquals(200, get(admin, "/admin/rooms").statusCode());
    assertEquals(200, get(admin, "/admin/users?q=an").statusCode());
    String csrf = authToken(admin);
    assertEquals(
        400,
        post(admin, "/admin/access", Map.of("csrf", csrf, "id", "1", "role", "USER")).statusCode());
    assertEquals(
        302,
        post(admin, "/admin/access", Map.of("csrf", csrf, "id", "3", "role", "USER")).statusCode());
    assertEquals(302, get(binh, "/account/rooms").statusCode());
    assertNull(new UserDao().authenticate("binh@trogan.local", "User@123"));
    assertEquals(
        302,
        post(
                admin,
                "/admin/access",
                Map.of("csrf", csrf, "id", "3", "role", "ADMIN", "active", "on"))
            .statusCode());
    var promoted = login("binh@trogan.local", "User@123");
    assertEquals(200, get(promoted, "/admin/users").statusCode());
    assertEquals(
        302,
        post(
                admin,
                "/admin/access",
                Map.of("csrf", csrf, "id", "3", "role", "USER", "active", "on"))
            .statusCode());
    assertEquals(403, get(promoted, "/admin/users").statusCode());
  }

  @Test
  @Order(8)
  void publicHiddenAndLockedOwnersAreNotVisible() throws Exception {
    String csrf = authToken(admin);
    assertEquals(
        302,
        post(admin, "/admin/moderate", Map.of("csrf", csrf, "id", "1", "status", "HIDDEN"))
            .statusCode());
    assertEquals(404, get(guest, "/room?id=1").statusCode());
    assertEquals(
        302,
        post(admin, "/admin/moderate", Map.of("csrf", csrf, "id", "1", "status", "REJECTED"))
            .statusCode());
    assertEquals(404, get(guest, "/room?id=1").statusCode());
    new RoomDao().moderate(1, "APPROVED");
    new UserDao().updateAccess(1, 2, "USER", false);
    assertEquals(404, get(guest, "/room?id=1").statusCode());
    new UserDao().updateAccess(1, 2, "USER", true);
  }

  @Test
  @Order(9)
  void passwordHashAndSqlInjection() throws Exception {
    String h = Passwords.hash("hello-password");
    assertTrue(Passwords.matches("hello-password", h));
    assertFalse(Passwords.matches("wrong", h));
    assertFalse(Passwords.matches("x", "broken"));
    assertNotEquals(h, Passwords.hash("hello-password"));
    assertNull(new UserDao().authenticate("' OR 1=1 --", "x"));
    var injection = get(guest, "/rooms?q=%27%20OR%201%3D1%20--");
    assertEquals(200, injection.statusCode(), injection.body());
    assertTrue(injection.body().contains("0 kết quả"), injection.body());
  }

  @Test
  @Order(10)
  void logoutInvalidatesSession() throws Exception {
    var c = login("an@trogan.local", "User@123");
    assertEquals(302, post(c, "/logout", Map.of("csrf", authToken(c))).statusCode());
    assertEquals(302, get(c, "/account/rooms").statusCode());
    assertEquals(404, get(guest, "/unknown").statusCode());
    assertEquals(404, get(guest, "/WEB-INF/views/admin.jsp").statusCode());
  }
}
