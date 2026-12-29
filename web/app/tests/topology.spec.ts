import { expect, test } from "@playwright/test";
test("whole catalog topology changes with layers and exposes component membership", async ({
  page,
}, testInfo) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/#/indicators/v2026.12");
  await page.getByRole("link", { name: "Explore catalog topology →" }).click();
  const summary = page.getByRole("region", { name: "Topology summary" });
  await expect(
    summary.getByRole("heading", { name: "3 connected groups" }),
  ).toBeVisible();
  await expect(summary).toContainText("964");
  await expect(summary).toContainText("134 of 152");
  await expect(summary).toContainText("1,301");
  await page.screenshot({ path: testInfo.outputPath("topology-overview.png") });
  await page.getByRole("checkbox", { name: /Domain membership/ }).click();
  await expect(
    summary.getByRole("heading", { name: "42 connected groups" }),
  ).toBeVisible();
  await expect(summary).toContainText("533");
  await page.getByRole("button", { name: "Clear layers" }).click();
  await expect(
    summary.getByRole("heading", { name: "152 connected groups" }),
  ).toBeVisible();
  await expect(summary).toContainText("152 are isolated");
  await page.reload();
  await expect(
    summary.getByRole("heading", { name: "152 connected groups" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Reset default" }).click();
  await expect(
    summary.getByRole("heading", { name: "3 connected groups" }),
  ).toBeVisible();
  const groups = page.getByRole("region", { name: "Connected groups" });
  await groups.getByRole("button", { name: /Group 2 · 14 indicators/ }).click();
  const members = page.getByRole("region", { name: "Dictionary members" });
  await expect(members.getByRole("status")).toHaveText(
    "14 matching indicators",
  );
  await groups
    .getByRole("button", { name: "All indicators", exact: true })
    .click();
  await members.getByRole("searchbox").fill("mortgage");
  await members.getByRole("button", { name: /30-year PMMS/ }).click();
  const inspector = page.getByRole("region", { name: "Indicator connections" });
  await expect(inspector.getByText("Housing · Reference only")).toBeVisible();
  await expect(
    inspector.getByText("Context candidate · indeterminate relationship"),
  ).toBeVisible();
  await expect(inspector.getByText(/No mortgage calculation/)).toBeVisible();
  await page.screenshot({
    path: testInfo.outputPath("reference-only-topology.png"),
  });
  await inspector
    .getByRole("link", { name: "Open indicator profile →" })
    .click();
  await expect(
    page.getByRole("heading", { name: "No cleared numeric data" }),
  ).toBeVisible();
  await expect(page.getByRole("button", { name: "Explore data" })).toHaveCount(
    0,
  );
  await page.getByRole("link", { name: "Return to catalog topology" }).click();
  await expect(inspector.getByText("Housing · Reference only")).toBeVisible();
  expect(errors).toEqual([]);
});
test("topology and profiles preserve a comparison and show exact contextual relationships", async ({
  page,
}, testInfo) => {
  await page.goto("/");
  await page
    .getByRole("button", { name: /Has pay kept up with prices/ })
    .click();
  const original = page.url();
  const view = new URLSearchParams(new URL(original).hash.split("?")[1]).get(
    "view",
  );
  await page.getByRole("link", { name: "Indicators", exact: true }).click();
  await page.getByRole("link", { name: "Explore catalog topology →" }).click();
  const members = page.getByRole("region", { name: "Dictionary members" });
  await members.getByRole("searchbox").fill("hourly pay");
  await members.getByRole("button", { name: /^Hourly pay/ }).click();
  const inspector = page.getByRole("region", { name: "Indicator connections" });
  await expect(
    inspector.getByRole("heading", {
      name: "How inflation-adjusted hourly pay is constructed",
    }),
  ).toBeVisible();
  await expect(inspector.getByText(/Shown for interpretation/)).toBeVisible();
  await page.getByRole("checkbox", { name: /Curated relationships/ }).click();
  await expect(
    inspector.getByText("Included in the current pair counts."),
  ).toBeVisible();
  await inspector
    .getByRole("link", { name: "Open indicator profile →" })
    .click();
  await expect(
    page.getByRole("region", { name: "Related indicators" }),
  ).toContainText("Reviewed descriptive comparison");
  await page.screenshot({
    path: testInfo.outputPath("profile-relationships.png"),
    fullPage: true,
  });
  expect(
    new URLSearchParams(new URL(page.url()).hash.split("?")[1]).get("view"),
  ).toBe(view);
  await page.getByRole("link", { name: "Return to comparison" }).click();
  expect(page.url()).toBe(original);
});
