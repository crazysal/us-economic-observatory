// @vitest-environment node
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { StaticEvidenceProvider } from "../src/data/provider";
import type { Pack } from "../src/domain/contracts";
const read = (name: string) =>
  JSON.parse(readFileSync("public/evidence/" + name, "utf8"));
const release_id = "v2026.12";
const provider = () => new StaticEvidenceProvider(async (name) => read(name));
it("partitions the entire catalog, ranking everyday aliases while keeping rights gates unchanged", async () => {
  const p = provider(),
    all = await p.searchMeasures({ release_id });
  const guide = (await p.getContent(release_id)).indicator_guide!;
  expect(
    guide.groups.map(
      (g) => all.filter((m) => g.domains.includes(m.domain)).length,
    ),
  ).toEqual([29, 36, 19, 20, 37, 11]);
  expect(Object.keys(guide.profiles).sort()).toEqual(
    (await p.searchMeasures({ release_id, availableOnly: true }))
      .map((m) => m.metric_id)
      .sort(),
  );
  for (const [query, expected] of [
    ["cost of living", ["cpi", "food_cpi"]],
    ["groceries", ["food_cpi"]],
    ["hourly pay", ["ahe", "real_ahe"]],
    ["house-prices", ["house_hpi"]],
    ["interest rates", ["fedfunds", "yield10", "yield_real", "mortgage"]],
  ] as const) {
    const ids = (await p.searchMeasures({ release_id, text: query })).map(
      (m) => m.metric_id,
    );
    expect(ids).toEqual(expect.arrayContaining([...expected]));
    if (query === "house-prices") expect(ids[0]).toBe("house_hpi");
  }
  expect(
    await p.searchMeasures({
      release_id,
      text: "interest rates",
      availableOnly: true,
    }),
  ).toEqual([]);
  expect(
    (
      await p.getCapabilities({ release_id, metric_id: "median_income" })
    ).levels.map((s) => s.year),
  ).toEqual([2024, 2025]);
});
it("rejects guide entries for an unreviewed ID, wrong release, or overlapping domains", async () => {
  for (const mutate of [
    (p: Pack) => {
      p.content.indicator_guide!.profiles.od_new =
        p.content.indicator_guide!.profiles.cpi!;
    },
    (p: Pack) => {
      p.content.indicator_guide!.release_id = "v2028.01";
    },
    (p: Pack) => {
      p.content.indicator_guide!.groups[1]!.domains.push("Prices");
    },
  ]) {
    const invalid = read(release_id + ".json");
    mutate(invalid);
    const p = new StaticEvidenceProvider(async (name) =>
      name === "index.json" ? read(name) : invalid,
    );
    await expect(p.getContent(release_id)).rejects.toThrow(
      "Unsafe indicator guide",
    );
  }
});
it("reads the prior content schema without the optional guide", async () => {
  const legacy = read(release_id + ".json");
  delete legacy.content.indicator_guide;
  const p = new StaticEvidenceProvider(async (name) =>
    name === "index.json" ? read(name) : legacy,
  );
  expect((await p.searchMeasures({ release_id })).length).toBe(152);
  expect((await p.getContent(release_id)).indicator_guide).toBeUndefined();
});
