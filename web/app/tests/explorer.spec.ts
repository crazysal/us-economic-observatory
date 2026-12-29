import { expect, test } from "@playwright/test";
test("search, choose a measure, change time, inspect evidence and reopen shared view", async ({
  page,
}, testInfo) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/");
  await expect(page.getByText("6 of 152")).toBeVisible();
  await page.getByRole("searchbox").fill("wages");
  await page
    .getByRole("button", { name: /Private average hourly earnings/ })
    .click();
  const detail = page.getByRole("region", { name: "Investigation" });
  await expect(
    detail.getByRole("heading", {
      name: "Private average hourly earnings",
      exact: true,
    }),
  ).toBeVisible();
  await expect(detail.locator(".stat strong")).not.toBeEmpty();
  await expect(detail.locator(".chart svg.marks")).toBeVisible();
  await expect(
    detail.getByLabel("Observation period", { exact: true }),
  ).toHaveValue("2026");
  await detail
    .getByLabel("Observation period", { exact: true })
    .selectOption("2025");
  await expect(detail.locator(".stat-period")).toContainText("2025");
  await detail.getByLabel("View", { exact: true }).selectOption("change");
  await detail.getByLabel("Baseline period").selectOption("2019");
  await expect(detail.locator(".stat-period")).toContainText("2019");
  await expect(detail.locator(".stat strong")).toContainText("%");
  await detail
    .getByText("View exact observations and periods", { exact: true })
    .click();
  await expect(detail.getByRole("table")).toBeVisible();
  await expect(
    detail.getByRole("link", { name: /Original publisher/ }),
  ).toBeVisible();
  const url = page.url(),
    expected = await detail.locator(".stat strong").innerText();
  await page.reload();
  await expect(detail.locator(".stat strong")).toHaveText(expected);
  expect(page.url()).toBe(url);
  await expect(
    detail.getByLabel("Observation period", { exact: true }),
  ).toHaveValue("2025");
  await expect(detail.getByLabel("Baseline period")).toHaveValue("2019");
  await expect(detail.locator(".chart svg.marks")).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth + 1,
    ),
  ).toBe(true);
  await page.screenshot({
    path: testInfo.outputPath("exploration.png"),
    fullPage: true,
  });
  expect(errors).toEqual([]);
});
test("unreviewed indicators and missing exact slots are meaningful nonnumeric states", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("searchbox").fill("student");
  await page
    .getByRole("button", { name: /New international enrollment/ })
    .click();
  const detail = page.getByRole("region", { name: "Investigation" });
  await expect(
    detail.getByRole("heading", { name: "not reviewed", exact: true }),
  ).toBeVisible();
  await expect(detail.locator(".stat")).toHaveCount(0);
  await page.getByRole("searchbox").fill("median household money income");
  await page
    .getByRole("button", { name: /Real median household money income/ })
    .click();
  await expect(
    detail.getByLabel("Observation period", { exact: true }),
  ).toHaveValue("2025");
  await detail
    .getByLabel("Observation period", { exact: true })
    .selectOption("2026");
  await expect(
    detail.getByRole("heading", { name: "unavailable", exact: true }),
  ).toBeVisible();
  await expect(detail.locator(".stat")).toHaveCount(0);
});
test("keyboard skip link and invalid shared state", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("link", { name: "Skip to explorer" }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.locator("main")).toBeFocused();
  await page.goto("/#/explore?view=bad");
  await expect(page.getByRole("alert")).toContainText("invalid or unsupported");
  await page.getByRole("button", { name: "Reset view" }).click();
  await expect(
    page.getByRole("heading", { name: "Choose a question or indicator" }),
  ).toBeVisible();
});
