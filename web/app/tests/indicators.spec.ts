import { expect, test } from "@playwright/test";

test("browse topics, find everyday terms, read CPI and open a release-qualified profile", async ({
  page,
}, testInfo) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/");
  await page.getByRole("link", { name: "Indicators", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Get to know the economy." }),
  ).toBeVisible();
  await expect(page.getByText("6 of 152")).toBeVisible();
  const topics = page.getByRole("region", { name: "Browse by topic" });
  await expect(topics.getByRole("button")).toHaveCount(6);
  await expect(
    topics.getByRole("button", { name: /Household economy/ }),
  ).toContainText("29 indicators · 6 with data");
  await expect(
    topics.getByRole("button", { name: /Work, education/ }),
  ).toContainText("36 indicators · 0 with data");
  await page.screenshot({
    path: testInfo.outputPath("indicator-library.png"),
    fullPage: true,
  });
  const search = page.getByRole("searchbox", {
    name: "Search in everyday language",
  });
  const results = page.getByRole("region", { name: "Indicator results" });
  await topics.getByRole("button", { name: /Work, education/ }).click();
  await expect(results.getByRole("status")).toHaveText("36 indicators");
  await expect(results.getByRole("link")).toHaveCount(24);
  await results.getByRole("button", { name: /Show more/ }).click();
  await expect(results.getByRole("link")).toHaveCount(36);
  await page.getByLabel("Data availability").selectOption("available");
  await expect(
    results.getByText("No indicators match these filters."),
  ).toBeVisible();
  await page
    .getByRole("region", { name: "Find indicators" })
    .getByRole("button", { name: "Clear filters" })
    .click();
  await search.fill("cost of living");
  await expect(
    results.getByRole("link", { name: /Consumer prices/ }),
  ).toBeVisible();
  const activeFilters = new URLSearchParams(
    new URL(page.url()).hash.split("?")[1],
  );
  expect(activeFilters.get("q")).toBe("cost of living");
  expect(activeFilters.has("topic")).toBe(false);
  expect(activeFilters.has("availability")).toBe(false);
  await expect(
    results.getByRole("link", { name: /Grocery prices/ }),
  ).toBeVisible();
  await search.fill("groceries");
  await expect(
    results.getByRole("link", { name: /Grocery prices/ }),
  ).toBeVisible();
  await search.fill("hourly pay");
  await expect(results.getByRole("link", { name: /hourly pay/i })).toHaveCount(
    2,
  );
  await search.fill("house prices");
  await expect(
    results.getByRole("link", { name: /Home prices/ }),
  ).toBeVisible();
  await search.fill("cost of living");
  const cpi = results.getByRole("link", { name: /Consumer prices/ });
  await expect(cpi).toBeVisible();
  await cpi.focus();
  await page.keyboard.press("Enter");
  await expect(
    page.getByRole("heading", { name: "Consumer prices (CPI)" }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Consumer prices (CPI)" }),
  ).toBeFocused();
  await expect(page.getByText(/base period 1982–84 equals 100/)).toBeVisible();
  await expect(
    page.getByText(/population average, not your household/),
  ).toBeVisible();
  await expect(
    page
      .getByRole("list", { name: "Observation availability by year" })
      .getByRole("listitem"),
  ).toHaveCount(8);
  await expect(
    page.getByRole("link", { name: /Original publisher methodology/ }),
  ).toHaveAttribute("href", "https://data.bls.gov/timeseries/CUSR0000SA0");
  await expect(
    page.getByRole("button", { name: "Add to current comparison" }),
  ).toHaveCount(0);
  const profileUrl = page.url();
  expect(profileUrl).toContain("/indicators/v2026.12/cpi");
  await page.reload();
  await expect(
    page.getByRole("heading", { name: "Consumer prices (CPI)" }),
  ).toBeVisible();
  expect(page.url()).toBe(profileUrl);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth + 1,
    ),
  ).toBe(true);
  await page.screenshot({
    path: testInfo.outputPath("cpi-profile.png"),
    fullPage: true,
  });
  await page.getByRole("button", { name: "Explore data" }).click();
  await expect(
    page
      .getByRole("region", { name: "Investigation" })
      .getByLabel("Observation period", { exact: true }),
  ).toHaveValue("2026");
  expect(errors).toEqual([]);
});

test("partial and nonnumeric profiles do not imply zero or expose unreviewed evidence", async ({
  page,
}, testInfo) => {
  await page.goto("/#/indicators/v2026.12/median_income");
  await expect(
    page.getByRole("heading", { name: "Typical household income" }),
  ).toBeVisible();
  await expect(
    page.getByText(
      "2 cleared observations · 1 reviewed percent-change window.",
      { exact: false },
    ),
  ).toBeVisible();
  await expect(
    page.locator(".coverage-grid li").filter({ hasText: "2026" }),
  ).toContainText("Unavailable");
  await expect(
    page.locator(".coverage-grid li").filter({ hasText: "2019" }),
  ).toContainText("Not cleared");
  await page.screenshot({
    path: testInfo.outputPath("partial-profile.png"),
    fullPage: true,
  });
  await page.goto("/#/indicators/v2026.12");
  await page.getByRole("searchbox").fill("interest rates");
  const results = page.getByRole("region", { name: "Indicator results" });
  await expect(
    results.getByRole("link", { name: /30-year PMMS/ }),
  ).toBeVisible();
  await results.getByRole("link", { name: /30-year PMMS/ }).click();
  await expect(
    page.getByRole("heading", { name: "No cleared numeric data" }),
  ).toBeVisible();
  await expect(
    page.getByText("Reference only", { exact: true }).first(),
  ).toBeVisible();
  await expect(page.getByRole("button", { name: "Explore data" })).toHaveCount(
    0,
  );
  await expect(
    page.getByRole("link", { name: /Original publisher/ }),
  ).toHaveCount(0);
  await expect(page.locator(".profile-value")).toHaveCount(0);
  await page.screenshot({
    path: testInfo.outputPath("reference-profile.png"),
    fullPage: true,
  });
  await page.goto("/#/indicators/v2026.12/od_new");
  await expect(
    page.getByRole("heading", { name: "No cleared numeric data" }),
  ).toBeVisible();
  await expect(
    page.getByText("Not yet reviewed", { exact: true }).first(),
  ).toBeVisible();
  await page.goto("/#/indicators/v2099.01/cpi");
  await expect(page.getByRole("alert")).toContainText("not available");
  await page.goto("/#/indicators/v2026.12/does-not-exist");
  await expect(page.getByRole("alert")).toContainText(
    "not in the selected evidence release",
  );
});

test("contextual add preserves the recipe and back navigation", async ({
  page,
}) => {
  await page.goto("/");
  await page
    .getByRole("button", { name: /Has pay kept up with prices/ })
    .click();
  const workspace = page.getByRole("region", { name: "Investigation" });
  await expect(workspace.getByRole("article")).toHaveCount(3);
  const original = page.url();
  const recipe = JSON.parse(
    new URLSearchParams(new URL(original).hash.split("?")[1]).get("view")!,
  );
  await page.getByRole("link", { name: "Indicators", exact: true }).click();
  await expect(
    page.getByRole("link", { name: "Return to comparison" }),
  ).toBeVisible();
  await page.getByRole("searchbox").fill("house prices");
  await page.getByRole("link", { name: /Home prices/ }).click();
  await expect(
    page.getByRole("button", { name: "Add to current comparison" }),
  ).toBeEnabled();
  await page.reload();
  await expect(
    page.getByRole("button", { name: "Add to current comparison" }),
  ).toBeEnabled();
  await page.getByRole("link", { name: "Return to comparison" }).click();
  await expect(workspace.getByRole("article")).toHaveCount(3);
  expect(page.url()).toBe(original);
  await page.goBack();
  await page.getByRole("button", { name: "Add to current comparison" }).click();
  await expect(workspace.getByRole("article")).toHaveCount(4);
  const added = JSON.parse(
    new URLSearchParams(new URL(page.url()).hash.split("?")[1]).get("view")!,
  );
  expect(added.selections.slice(0, 3)).toEqual(recipe.selections);
  expect(added.alignment).toBe(recipe.alignment);
  expect(added.selections[3]).toMatchObject({
    metric_id: "house_hpi",
    year: 2026,
    operation: "level",
  });
  await page.goBack();
  await expect(
    page.getByRole("heading", { name: "Home prices", exact: true }),
  ).toBeVisible();
});

test("invalid comparison context does not expose a contextual action", async ({
  page,
}) => {
  await page.goto("/#/indicators/v2026.12/cpi?view=bad");
  await expect(
    page.getByRole("heading", { name: "Consumer prices (CPI)" }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Add to current comparison" }),
  ).toHaveCount(0);
  await expect(
    page.getByRole("button", { name: "Explore data" }),
  ).toBeEnabled();
});
