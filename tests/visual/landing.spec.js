const { test, expect } = require("@playwright/test");

test.use({ baseURL: "http://127.0.0.1:8000" });

test.describe("landing page", () => {
  test("shows the UI block catalog", async ({ page }) => {
    await page.goto("/");

    await expect(page).toHaveTitle(/UI for Python apps/);
    await expect(page.locator("h1")).toContainText("Jinja.");
    await expect(page.locator("#blocks")).toContainText("Composition blocks");
    await expect(page.locator("#messenger-block")).toContainText("Maya Santos");
    await expect(page.locator("#login-block")).toContainText("Welcome back");
    await expect(page.locator("#signup-block")).toContainText("Create your account");
    await expect(page.locator("#admin-block")).toContainText("Recent orders");
  });

  test("features the messenger blocks", async ({ page }) => {
    await page.goto("/");

    const showcase = page.locator("#messenger");
    await expect(showcase).toContainText("Chats and calls, rendered on the server.");
    await expect(showcase).toContainText("mobile_chat_list");
    await expect(showcase).toContainText("mobile_call");
    await expect(page.getByRole("link", { name: /See the messenger/ })).toBeVisible();
  });

  test("messenger preview switches between light and dark", async ({ page }) => {
    await page.goto("/");

    const showcase = page.locator("[data-msg-showcase]");
    const dark = showcase.locator('[data-msg-theme-option="dark"]');
    const light = showcase.locator('[data-msg-theme-option="light"]');

    await dark.click();
    await expect(showcase).toHaveAttribute("data-msg-theme", "dark");
    await expect(dark).toHaveAttribute("aria-pressed", "true");
    await expect(light).toHaveAttribute("aria-pressed", "false");

    await light.click();
    await expect(showcase).toHaveAttribute("data-msg-theme", "light");
  });

  test("mobile navigation exposes the block links", async ({ page }) => {
    test.skip(test.info().project.name !== "mobile", "Mobile navigation is covered by the mobile project.");
    await page.goto("/");

    const menuButton = page.locator("[data-menu-toggle]");
    const mobileMenu = page.locator("[data-mobile-menu]");

    await expect(mobileMenu).toBeHidden();
    await menuButton.click();
    await expect(menuButton).toHaveAttribute("aria-expanded", "true");
    await expect(mobileMenu).toBeVisible();
    await expect(mobileMenu).toContainText("UI blocks");
    await expect(mobileMenu).toContainText("Messenger");
  });

  test("saves review screenshots", async ({ page }, testInfo) => {
    // Not a pixel comparison: the landing page loads fonts and Tailwind from CDNs.
    // The pictures land in test-results/ so reviewers can see the page from CI.
    await page.goto("/");
    await page.waitForLoadState("networkidle");
    await page.screenshot({ path: testInfo.outputPath("landing.png"), fullPage: true });
    await page.locator("#messenger").screenshot({ path: testInfo.outputPath("messenger.png") });
    await page.locator('[data-msg-theme-option="dark"]').click();
    await page.locator("#messenger").screenshot({ path: testInfo.outputPath("messenger-dark.png") });
  });
});
