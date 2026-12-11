// Run using Node with Playwright installed. Optional PLAYWRIGHT_PATH for the bundled runtime.
const { chromium } = require(process.env.PLAYWRIGHT_PATH || "playwright");
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
(async () => {
  const output = path.join(__dirname, "../.runtime/screenshots");
  fs.mkdirSync(output, { recursive: true });
  const browser = await chromium.launch({ headless: true, channel: "msedge" });
  try {
    const page = await browser.newPage({
      viewport: { width: 1440, height: 1050 },
    });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    const base = process.env.APP_URL || "http://127.0.0.1:8089/tro-gan";
    const response = await page.goto(base + "/rooms");
    assert.equal(response.status(), 200);
    await page.screenshot({
      path: path.join(output, "home-desktop.png"),
      fullPage: true,
    });
    assert.equal(await page.locator(".room-card").count(), 6);
    await page.selectOption("#district", "1");
    await page.fill("#min", "2200000");
    await page.fill("#max", "2500000");
    await page.getByRole("button", { name: "Tìm phòng", exact: true }).click();
    await page.waitForURL(/district=1/);
    assert.equal(await page.locator(".room-card").count(), 1);
    await page.locator(".room-card h2 a").click();
    await page.waitForURL(/\/room\?id=/);
    assert.match(await page.locator("h1").innerText(), /Bách khoa/);
    await page.screenshot({
      path: path.join(output, "detail-desktop.png"),
      fullPage: true,
    });
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(base + "/rooms");
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth,
      ),
    );
    await page.screenshot({
      path: path.join(output, "home-mobile.png"),
      fullPage: true,
    });
    await page.goto(base + "/login");
    await page.fill("#email", "an@trogan.local");
    await page.fill("#password", "User@123");
    await page.getByRole("button", { name: "Đăng nhập", exact: true }).click();
    await page.waitForURL(base + "/rooms");
    await page.goto(base + "/account/new");
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth,
      ),
    );
    await page.screenshot({
      path: path.join(output, "form-mobile.png"),
      fullPage: true,
    });
    await page.fill("#title", "Phòng kiểm thử trình duyệt");
    await page.selectOption("#districtId", "1");
    await page.fill("#address", "88 Đường Thử Nghiệm");
    await page.fill("#price", "2400000");
    await page.fill("#area", "24");
    await page.fill(
      "#description",
      "Tin kiểm thử trình duyệt, phòng có bếp và vệ sinh riêng.",
    );
    await page.getByRole("button", { name: "Lưu và gửi duyệt" }).click();
    await page.waitForURL(base + "/account/rooms");
    const row = page
      .locator("tr")
      .filter({ hasText: "Phòng kiểm thử trình duyệt" });
    assert.equal(await row.count(), 1);
    assert.match(await row.innerText(), /Chờ duyệt/);
    page.once("dialog", (dialog) => dialog.accept());
    await row.getByRole("button", { name: "Xóa", exact: true }).click();
    await page.waitForURL(base + "/account/rooms");
    assert.equal(
      await page
        .locator("tr")
        .filter({ hasText: "Phòng kiểm thử trình duyệt" })
        .count(),
      0,
    );
    await page.getByRole("button", { name: "Đăng xuất", exact: true }).click();
    await page.waitForURL(base + "/rooms");
    await page.goto(base + "/login");
    await page.fill("#email", "admin@trogan.local");
    await page.fill("#password", "Admin@123");
    await page.getByRole("button", { name: "Đăng nhập", exact: true }).click();
    await page.waitForURL(base + "/admin/rooms");
    await page.setViewportSize({ width: 1440, height: 1050 });
    await page.screenshot({
      path: path.join(output, "admin-desktop.png"),
      fullPage: true,
    });
    await page.goto(base + "/admin/users");
    assert.match(await page.locator("h1").innerText(), /tài khoản/);
    assert.deepEqual(errors, []);
    console.log(
      JSON.stringify({
        result: "PASS",
        screenshots: output,
        checks: [
          "desktop/mobile layout",
          "filter/detail",
          "login",
          "create pending room",
          "delete confirmation",
          "logout",
          "admin pages",
          "no JavaScript errors",
        ],
      }),
    );
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
