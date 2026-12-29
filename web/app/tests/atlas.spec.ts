import { expect, test, type Page } from "@playwright/test";
const route = "/#/indicators/v2026.12/atlas";
const graphParam = (page: Page) =>
  new URLSearchParams(new URL(page.url()).hash.split("?")[1]).get("graph");
const inspector = (page: Page) =>
  page
    .getByRole("complementary", { name: "Graph inspector" })
    .locator(".atlas-inspector");

async function openControls(page: Page) {
  await expect(
    page.getByRole("heading", { name: "Economic atlas", exact: true }),
  ).toBeVisible();
  const more = page.getByRole("button", { name: /^Graph controls/ });
  if (await more.isVisible()) await more.click();
}
async function find(page: Page, id: string, query: string) {
  await openControls(page);
  await page.getByRole("searchbox", { name: "Find an indicator" }).fill(query);
  await page
    .getByRole("combobox", { name: "Match", exact: true })
    .selectOption(id);
  await page.getByRole("button", { name: "Add to view", exact: true }).click();
  await expect(inspector(page).locator("h3").first()).toBeVisible();
}
test("live atlas renders the dictionary, transforms views, filters layers and supports inspection", async ({
  page,
}, testInfo) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/#/indicators/v2026.12");
  await page.getByRole("link", { name: "Open economic atlas →" }).click();
  await expect(
    page.getByRole("heading", { name: "Economic atlas" }),
  ).toBeVisible();
  const canvas = page.getByRole("group", {
    name: "Interactive economic atlas canvas",
  });
  await expect(canvas.locator("[data-node-id]")).toHaveCount(152);
  await page.screenshot({ path: testInfo.outputPath("atlas-global.png") });
  await canvas.screenshot({ path: testInfo.outputPath("atlas-canvas.png") });
  await openControls(page);
  await page
    .getByRole("combobox", { name: "Connections", exact: true })
    .selectOption("pairs");
  await expect(canvas.locator(".atlas-edge")).not.toHaveCount(0);
  await page.getByRole("button", { name: "All layers", exact: true }).click();
  await page.screenshot({ path: testInfo.outputPath("atlas-all-edges.png") });
  await page.getByRole("button", { name: "No layers", exact: true }).click();
  await expect(canvas.locator(".atlas-edge")).toHaveCount(0);
  await expect(page.locator(".atlas-count-row")).toContainText("152 isolated");
  await page.getByRole("button", { name: "All layers", exact: true }).click();
  await page
    .getByRole("combobox", { name: "View", exact: true })
    .selectOption("domain");
  await page
    .getByRole("combobox", { name: "Domain", exact: true })
    .selectOption("Housing");
  const nodes = await canvas.locator("[data-node-id]").count();
  expect(nodes).toBeGreaterThan(1);
  expect(nodes).toBeLessThan(152);
  await page.getByRole("button", { name: "Fit view" }).click();
  const transform = await canvas
    .locator("g[transform^='translate']")
    .first()
    .getAttribute("transform");
  await page.getByRole("button", { name: "Zoom in" }).click();
  expect(
    await canvas
      .locator("g[transform^='translate']")
      .first()
      .getAttribute("transform"),
  ).not.toBe(transform);
  await page
    .getByRole("combobox", { name: "Layout", exact: true })
    .selectOption("relaxed");
  await expect(canvas.locator("[data-node-id]")).toHaveCount(nodes);
  await find(page, "mortgage", "mortgage");
  await expect(inspector(page)).toContainText("Reference only");
  await inspector(page)
    .getByRole("button", { name: "Focus neighborhood" })
    .click();
  await expect(
    page.getByRole("combobox", { name: "Focus", exact: true }),
  ).toHaveValue("mortgage");
  await page
    .getByRole("combobox", { name: "Depth", exact: true })
    .selectOption("2");
  await expect(canvas.locator("[data-node-id='mortgage']")).toHaveCount(1);
  await page.screenshot({
    path: testInfo.outputPath("atlas-neighborhood.png"),
  });
  await inspector(page).getByRole("button", { name: "Hide indicator" }).click();
  await expect(canvas.locator("[data-node-id='mortgage']")).toHaveCount(0);
  await page
    .getByText("Curated edge types · legend and individual visibility")
    .click();
  await page.getByRole("button", { name: "Restore hidden items" }).click();
  await expect(canvas.locator("[data-node-id='mortgage']")).toHaveCount(1);
  expect(errors).toEqual([]);
});
test("paths retain witnesses; user hypothesis edits and disconnected selection transfer without choosing time", async ({
  page,
}, testInfo) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto(route);
  await expect(
    page.getByRole("heading", { name: "Economic atlas" }),
  ).toBeVisible();
  await openControls(page);
  await page.getByRole("button", { name: "No layers", exact: true }).click();
  await page.getByLabel("Curated relationships", { exact: true }).click();
  await page
    .getByRole("combobox", { name: "From", exact: true })
    .selectOption("ahe");
  await page
    .getByRole("combobox", { name: "To", exact: true })
    .selectOption("mortgage");
  await page.getByRole("button", { name: "Find path", exact: true }).click();
  await expect(page.locator(".atlas-path-results")).toContainText("hop");
  await page.getByRole("button", { name: "Select path indicators" }).click();
  await expect(
    page.getByRole("region", { name: "Investigation selection" }),
  ).toContainText("Reference only");
  await page.getByRole("button", { name: "+ Add hypothesis" }).click();
  const editor = page.getByRole("region", {
    name: "Edit unreviewed hypothesis",
  });
  await editor
    .getByRole("combobox", { name: "From indicator" })
    .selectOption("ahe");
  await editor
    .getByRole("combobox", { name: "To indicator" })
    .selectOption("mortgage");
  await editor
    .getByLabel("Hypothesis label")
    .fill("Explore financing and earnings");
  await editor.getByLabel("Show proposed direction").click();
  await editor
    .getByRole("button", { name: "Save hypothesis and select endpoints" })
    .click();
  await expect(inspector(page)).toContainText("Your unreviewed hypothesis");
  await inspector(page)
    .getByRole("button", { name: "Edit hypothesis" })
    .click();
  await editor
    .getByLabel("Hypothesis label")
    .fill("Investigate mortgage context");
  await editor
    .getByRole("button", { name: "Save hypothesis and select endpoints" })
    .click();
  await expect(inspector(page)).toContainText("Investigate mortgage context");
  await page.screenshot({ path: testInfo.outputPath("atlas-hypothesis.png") });
  await page
    .getByRole("combobox", { name: "View", exact: true })
    .selectOption("selected");
  await expect
    .poll(() => JSON.parse(graphParam(page) ?? "{}").hypotheses?.[0]?.label)
    .toBe("Investigate mortgage context");
  const snapshot = JSON.parse(graphParam(page)!);
  expect(
    snapshot.nodes.map((n: { metric_id: string }) => n.metric_id),
  ).toContain("mortgage");
  expect(snapshot.hypotheses[0].label).toBe("Investigate mortgage context");
  expect(snapshot.selections).toBeUndefined();
  await page.getByRole("button", { name: "Continue to composition →" }).click();
  const selected = page.getByRole("region", {
    name: "Current investigation topology",
  });
  await expect(selected).toBeVisible();
  await expect(selected).toContainText("Context only");
  expect(
    new URLSearchParams(new URL(page.url()).hash.split("?")[1]).get("view"),
  ).toBeNull();
  await selected.getByText("Inspect transferred connections").click();
  await expect(selected).toContainText(
    "Your hypothesis · unreviewed, not evidence",
  );
  await page.screenshot({
    path: testInfo.outputPath("atlas-handoff.png"),
    fullPage: true,
  });
  await selected
    .getByRole("link", { name: "Return to economic atlas →" })
    .click();
  await expect(
    page.getByRole("region", { name: "Investigation selection" }),
  ).toContainText("Reference only");
  await page.reload();
  await expect(
    page.getByRole("region", { name: "Investigation selection" }),
  ).toContainText("Reference only");
  expect(errors).toEqual([]);
});
test("a graph selection is orthogonal to an existing investigation and can be reopened from a profile", async ({
  page,
}) => {
  await page.goto("/");
  await page
    .getByRole("button", { name: /Has pay kept up with prices/ })
    .click();
  const current = new URLSearchParams(
    new URL(page.url()).hash.split("?")[1],
  ).get("view");
  await page.getByRole("link", { name: "Indicators", exact: true }).click();
  await page.getByRole("link", { name: "Open economic atlas →" }).click();
  await find(page, "mortgage", "mortgage");
  await inspector(page)
    .getByRole("button", { name: "Select indicator", exact: true })
    .click();
  await inspector(page)
    .getByRole("link", { name: "Read indicator profile →" })
    .click();
  await expect(
    page.getByRole("heading", { name: "No cleared numeric data" }),
  ).toBeVisible();
  await page
    .getByRole("link", { name: "Return to economic atlas", exact: true })
    .click();
  await expect(
    page.getByRole("region", { name: "Investigation selection" }),
  ).toContainText("Reference only");
  await page.getByRole("button", { name: "Continue to composition →" }).click();
  await expect(
    page.getByRole("region", { name: "Current investigation topology" }),
  ).toContainText("Context only");
  expect(
    new URLSearchParams(new URL(page.url()).hash.split("?")[1]).get("view"),
  ).toBe(current);
});

test("direct canvas gestures move nodes, pan and pinch", async ({
  page,
  context,
  isMobile,
}) => {
  await page.goto(route);
  const canvas = page.getByRole("group", {
    name: "Interactive economic atlas canvas",
  });
  await expect(canvas.locator("[data-node-id]")).toHaveCount(152);
  await openControls(page);
  await page
    .getByRole("combobox", { name: "View", exact: true })
    .selectOption("domain");
  await page
    .getByRole("combobox", { name: "Domain", exact: true })
    .selectOption("Households");
  await page.getByRole("button", { name: "No layers", exact: true }).click();
  await page.getByRole("button", { name: "Fit view" }).click();
  await canvas.scrollIntoViewIfNeeded();
  const world = canvas.locator("g[transform^='translate']").first();
  const before = await world.getAttribute("transform");
  if (isMobile) {
    const b = (await canvas.boundingBox())!,
      x = b.x + b.width / 2,
      y = b.y + b.height / 2;
    const cdp = await context.newCDPSession(page);
    await cdp.send("Input.dispatchTouchEvent", {
      type: "touchStart",
      touchPoints: [
        { x: x - 35, y, id: 1 },
        { x: x + 35, y, id: 2 },
      ],
    });
    await cdp.send("Input.dispatchTouchEvent", {
      type: "touchMove",
      touchPoints: [
        { x: x - 85, y, id: 1 },
        { x: x + 85, y, id: 2 },
      ],
    });
    await cdp.send("Input.dispatchTouchEvent", {
      type: "touchEnd",
      touchPoints: [],
    });
    await expect(world).not.toHaveAttribute("transform", before!);
    await cdp.detach();
  } else {
    const node = canvas.locator("[data-node-id='ahe']");
    const n = (await node.locator("circle").first().boundingBox())!;
    const old = await node.getAttribute("transform");
    await page.mouse.move(n.x + n.width / 2, n.y + n.height / 2);
    await page.mouse.down();
    await page.mouse.move(n.x + n.width / 2 + 55, n.y + n.height / 2 + 25, {
      steps: 5,
    });
    await page.mouse.up();
    await expect(node).not.toHaveAttribute("transform", old!);
    const b = (await canvas.boundingBox())!;
    await page.mouse.move(b.x + 12, b.y + 12);
    await page.mouse.down();
    await page.mouse.move(b.x + 72, b.y + 42, { steps: 5 });
    await page.mouse.up();
    await expect(world).not.toHaveAttribute("transform", before!);
  }
});
