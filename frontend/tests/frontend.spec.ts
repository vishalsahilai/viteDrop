import { expect, test } from "@playwright/test";

const production = "http://127.0.0.1:3010";
const preview = "http://127.0.0.1:3011";
const protectedRoutes = [
  ["/donor/dashboard", "Donor Dashboard"],
  ["/donor/profile", "Donor Profile"],
  ["/donors/search", "Find Compatible Donors"],
  ["/requests/new", "Create Blood Request"],
  ["/requests", "Blood Requests"],
  ["/requests/layout-preview", "Request Details"],
  ["/admin/dashboard", "Admin Dashboard"],
];

test("public navigation, registration modes and safe form feedback", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(production);
  await page.getByRole("button", { name: "Open menu" }).click();
  await page
    .getByRole("navigation", { name: "Main navigation" })
    .getByRole("link", { name: "How It Works" })
    .click();
  await expect(page).toHaveURL(/#how-it-works/);
  await expect(page.getByRole("button", { name: "Open menu" })).toBeVisible();
  await page.goto(`${production}/auth`);
  await page.getByRole("button", { name: "Log in" }).click();
  await expect(page.getByText("Enter a valid email address.")).toBeVisible();
  await page.getByLabel("Email address").fill("qa@example.test");
  await page.locator("#account-password").fill("example-password");
  await page.getByRole("button", { name: "Show password" }).click();
  await expect(page.locator("#account-password")).toHaveAttribute(
    "type",
    "text",
  );
  await page.getByRole("button", { name: "Log in" }).click();
  await expect(page.getByRole("status")).toContainText(
    "Sign-in is unavailable",
  );
  await page.getByRole("link", { name: "Register", exact: true }).click();
  await expect(page.getByLabel("Blood group")).toBeVisible();
  await expect(page.getByLabel("Last donation date")).toBeVisible();
  await page.getByRole("checkbox", { name: "First-time donor" }).check();
  await expect(page.getByLabel("Last donation date")).toHaveCount(0);
  await page.getByRole("link", { name: "Hospital", exact: true }).click();
  await expect(page.getByLabel("Hospital name")).toBeVisible();
  await expect(page.getByLabel("Blood group")).toHaveCount(0);
});
test("production redirects all seven protected routes to authentication", async ({
  page,
}) => {
  for (const [route] of protectedRoutes) {
    await page.goto(`${production}${route}`);
    await expect(page).toHaveURL(
      `${production}/auth?next=${encodeURIComponent(route)}`,
    );
    await expect(
      page.getByRole("heading", { name: "Welcome back" }),
    ).toBeVisible();
  }
});
for (const width of [390, 768, 1440]) {
  test(`all nine layouts fit the viewport at ${width}px`, async ({
    page,
  }, testInfo) => {
    await page.setViewportSize({ width, height: width === 390 ? 844 : 1000 });
    for (const [route, heading] of [
      ["/", "Every Drop Counts. Every Life Matters."],
      ["/auth", "Welcome back"],
      ...protectedRoutes,
    ]) {
      const url = route === "/" || route === "/auth" ? production : preview;
      await page.goto(`${url}${route}`);
      await expect(
        page.getByRole("heading", { level: 1, name: heading, exact: true }),
      ).toBeVisible();
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
      ).toBeLessThanOrEqual(width);
      if (route === "/" || route === "/auth") {
        for (const image of await page.locator("main img:visible").all()) {
          await expect
            .poll(() =>
              image.evaluate((node: HTMLImageElement) => node.naturalWidth),
            )
            .toBeGreaterThan(0);
        }
      }
      if (
        (width === 390 || width === 1440) &&
        ["/", "/auth", "/donor/dashboard", "/admin/dashboard"].includes(route)
      ) {
        const name =
          route === "/" ? "home" : route.slice(1).replaceAll("/", "-");
        await page.screenshot({
          path: testInfo.outputPath(`${name}-${width}.png`),
          fullPage: true,
        });
      }
    }
  });
}
