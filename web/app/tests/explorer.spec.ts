import { readFileSync } from "node:fs";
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
  await detail.getByRole("button", { name: "Replace", exact: true }).click();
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

test("compose independent periods, compare, replay and export exact selections", async ({
  page,
}, testInfo) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/");
  await page
    .getByRole("button", { name: /Has pay kept up with prices/ })
    .click();
  const workspace = page.getByRole("region", {
    name: "Investigation",
    exact: true,
  });
  const cards = workspace.getByRole("article");
  await expect(cards).toHaveCount(3);
  await expect(
    workspace.getByText("Exact periods match", { exact: true }),
  ).toBeVisible();
  const pay = cards.nth(0),
    prices = cards.nth(1);
  await pay.getByLabel("Baseline period", { exact: true }).selectOption("2022");
  await expect(
    workspace.getByText("Periods do not match", { exact: true }),
  ).toBeVisible();
  await expect(
    prices.getByLabel("Baseline period", { exact: true }),
  ).toHaveValue("2019");
  await workspace.getByLabel("Compare periods").selectOption("native");
  await expect(
    workspace.getByText("Native periods", { exact: true }),
  ).toBeVisible();
  await pay.getByRole("button", { name: "Explore chart and evidence" }).click();
  await expect(pay.locator(".chart svg.marks")).toBeVisible();
  await pay.getByRole("button", { name: "Hide chart and evidence" }).click();
  await workspace.getByRole("button", { name: /Add indicator/ }).click();
  await page.getByRole("searchbox").fill("student");
  await page
    .getByRole("button", { name: /New international enrollment/ })
    .click();
  await expect(cards).toHaveCount(4);
  await expect(
    cards.nth(3).getByRole("heading", { name: "not reviewed" }),
  ).toBeVisible();
  await expect(
    workspace.getByText("Incomplete evidence", { exact: true }),
  ).toBeVisible();
  await expect(cards.nth(3).locator(".stat")).toHaveCount(0);
  const url = page.url();
  await page.reload();
  await expect(cards).toHaveCount(4);
  await expect(pay.getByLabel("Baseline period", { exact: true })).toHaveValue(
    "2022",
  );
  await expect(
    prices.getByLabel("Baseline period", { exact: true }),
  ).toHaveValue("2019");
  expect(page.url()).toBe(url);
  const jsonDownload = page.waitForEvent("download");
  await workspace.getByRole("button", { name: "Download JSON" }).click();
  const json = JSON.parse(
    readFileSync(await (await jsonDownload).path(), "utf8"),
  );
  expect(json.recipe.selections).toHaveLength(4);
  expect(json.recipe.selections[0].anchor_year).toBe(2022);
  expect(json.selections[3]).toMatchObject({
    disposition: "not_reviewed",
    value: null,
    definition: null,
    source_ids: [],
  });
  expect(json.sources.map((s: { id: string }) => s.id).sort()).toEqual(
    [
      ...new Set(
        json.selections.flatMap((r: { source_ids: string[] }) => r.source_ids),
      ),
    ].sort(),
  );
  const csvDownload = page.waitForEvent("download");
  await workspace.getByRole("button", { name: "Download CSV" }).click();
  const csv = readFileSync(await (await csvDownload).path(), "utf8");
  expect(csv).toContain('"requested_anchor_year"');
  expect(csv).toContain('"not_reviewed"');
  expect(csv).toContain('"sources_json"');
  await cards
    .nth(3)
    .getByRole("button", { name: "Replace", exact: true })
    .click();
  await page.getByRole("searchbox").fill("house price");
  await page
    .getByRole("button", { name: /FHFA purchase-only house-price index/ })
    .click();
  await expect(cards.nth(3)).toContainText(
    "FHFA purchase-only house-price index",
  );
  await cards
    .nth(3)
    .getByRole("button", { name: "Remove", exact: true })
    .click();
  await expect(cards).toHaveCount(3);
  await expect(pay.getByLabel("Baseline period", { exact: true })).toHaveValue(
    "2022",
  );
  await expect(
    workspace.getByText("Native periods", { exact: true }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth + 1,
    ),
  ).toBe(true);
  await page.screenshot({
    path: testInfo.outputPath("composable.png"),
    fullPage: true,
  });
  await workspace
    .getByRole("button", { name: /What changes if we look at just one year/ })
    .click();
  await expect(pay.getByLabel("Baseline period", { exact: true })).toHaveValue(
    "2025",
  );
  await page.goBack();
  await expect(pay.getByLabel("Baseline period", { exact: true })).toHaveValue(
    "2022",
  );
  expect(errors).toEqual([]);
});
