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
    assertFalse(home.body().contains("Phòng tầng 2 có cửa sổ thoáng Hòa Khánh"));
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

  @Test
  @Order(11)
  void pendingRoomCannotBeFavoritedAndHidesSaveButton() throws Exception {
    var binhFresh = login("binh@trogan.local", "User@123");
    var detail = get(binhFresh, "/room?id=9");
    assertEquals(200, detail.statusCode(), detail.body());
    assertFalse(detail.body().contains("Lưu phòng này"), detail.body());
    assertEquals(
        400,
        post(
                binhFresh,
                "/account/favorite",
                Map.of("csrf", authToken(binhFresh), "id", "9", "operation", "save"))
            .statusCode());
    assertFalse(new RoomDao().favoriteIds(3).contains(9L));
  }

  @Test
  @Order(12)
  void editFormFormatsNumbersCleanlyAndValidatesDecimalAndTrim() throws Exception {
    var edit = get(an, "/account/edit?id=1");
    assertEquals(200, edit.statusCode(), edit.body());
    assertTrue(edit.body().contains("value=\"2400000\""), edit.body());
    assertFalse(edit.body().contains("value=\"2400000.00\""), edit.body());
    assertTrue(edit.body().contains("value=\"24\""), edit.body());
    assertFalse(edit.body().contains("value=\"24.00\""), edit.body());

    var decimalVnd = roomFields(an);
    decimalVnd.put("price", "2500000.55");
    assertEquals(400, post(an, "/account/save", decimalVnd).statusCode());

    var trimmed = roomFields(an);
    trimmed.put("title", "Phòng kiểm thử cắt khoảng trắng");
    trimmed.put("price", " 2500000 ");
    trimmed.put("area", " 25.5 ");
    assertEquals(302, post(an, "/account/save", trimmed).statusCode());
    long id = new RoomDao().owned(2).get(0).id();
    var createdEdit = get(an, "/account/edit?id=" + id);
    assertTrue(createdEdit.body().contains("value=\"2500000\""), createdEdit.body());
    assertTrue(createdEdit.body().contains("value=\"25.5\""), createdEdit.body());
    assertEquals(
        302,
        post(an, "/account/delete", Map.of("csrf", authToken(an), "id", "" + id)).statusCode());
  }

  @Test
  @Order(13)
  void adminEditPreservesStatusAndReturnsToAdminRooms() throws Exception {
    var editPage = get(admin, "/account/edit?id=1");
    assertEquals(200, editPage.statusCode(), editPage.body());
    assertTrue(editPage.body().contains("/admin/rooms"), editPage.body());
    var original = new RoomDao().find(1);
    var fields = roomFields(admin);
    fields.put("id", "1");
    fields.put("title", original.title());
    fields.put("description", original.description());
    fields.put("address", original.address());
    fields.put("districtId", "" + original.districtId());
    fields.put("price", original.getPriceInput());
    fields.put("area", original.getAreaInput());
    fields.put("type", original.type());
    var saved = post(admin, "/account/save", fields);
    assertEquals(302, saved.statusCode());
    assertTrue(saved.headers().firstValue("Location").orElse("").endsWith("/admin/rooms"));
    assertEquals("APPROVED", new RoomDao().find(1).status());
  }

  @Test
  @Order(14)
  void paginationPastLastPageClampsToLastValidPage() throws Exception {
    var clamped = get(guest, "/rooms?page=5");
    assertEquals(200, clamped.statusCode(), clamped.body());
    assertTrue(clamped.body().contains("Phòng có gác gần Đại học Bách khoa"), clamped.body());
    assertFalse(clamped.body().contains("Chưa có phòng phù hợp"), clamped.body());
  }

  @Test
  @Order(15)
  void likeWildcardsAreEscapedAndAdminSearchCoversAddressOwnerPhone() throws Exception {
    var pct = get(guest, "/rooms?q=%25");
    assertEquals(200, pct.statusCode(), pct.body());
    assertTrue(pct.body().contains("0 kết quả"), pct.body());
    var under = get(guest, "/rooms?q=_");
    assertEquals(200, under.statusCode(), under.body());
    assertTrue(under.body().contains("0 kết quả"), under.body());

    var byAddr =
        get(
            admin,
            "/admin/rooms?q="
                + URLEncoder.encode("Nguyễn Lương Bằng", java.nio.charset.StandardCharsets.UTF_8));
    assertTrue(byAddr.body().contains("Phòng có gác gần Đại học Bách khoa"), byAddr.body());
    var byOwner =
        get(
            admin,
            "/admin/rooms?q="
                + URLEncoder.encode("Người đăng An", java.nio.charset.StandardCharsets.UTF_8));
    assertTrue(byOwner.body().contains("Phòng có gác gần Đại học Bách khoa"), byOwner.body());
    var byPhone = get(admin, "/admin/users?q=0900000002");
    assertTrue(byPhone.body().contains("an@trogan.local"), byPhone.body());
  }

  @Test
  @Order(16)
  void sessionCookieSetsHttpOnlyAndSameSiteLax() throws Exception {
    var fresh = client();
    var home = get(fresh, "/rooms");
    String cookies = String.join("; ", home.headers().allValues("Set-Cookie"));
    assertTrue(cookies.toLowerCase(Locale.ROOT).contains("httponly"), cookies);
    assertTrue(cookies.toLowerCase(Locale.ROOT).contains("samesite=lax"), cookies);
  }

  @Test
  @Order(17)
  void cleanVariantCUsesLocalRoomPhotosAndNoDemoSlop() throws Exception {
    var home = get(guest, "/rooms");
    assertEquals(200, home.statusCode(), home.body());
    assertTrue(home.body().contains("/assets/rooms/room-"), home.body());
    assertFalse(home.body().contains("room.svg"), home.body());
    assertFalse(home.body().contains("intro-note"), home.body());
    assertFalse(home.body().contains("Bài tập lớn"), home.body());

    var detail = get(guest, "/room?id=1");
    assertEquals(200, detail.statusCode(), detail.body());
    assertTrue(detail.body().contains("/assets/rooms/room-1.jpg"), detail.body());
    assertFalse(detail.body().contains("tin mẫu phục vụ bài tập"), detail.body());
    assertFalse(detail.body().contains("<span>Đã duyệt</span>"), detail.body());

    assertEquals(200, get(guest, "/assets/rooms/room-1.jpg").statusCode());
  }
}
