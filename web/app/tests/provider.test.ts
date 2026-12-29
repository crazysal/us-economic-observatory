// @vitest-environment node
import { beforeEach, describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { StaticEvidenceProvider } from "../src/data/provider";
import { decodeRecipe, encodeRecipe } from "../src/domain/recipe";
import {
  packSchema,
  recipeSchema,
  type InvestigationRecipe,
} from "../src/domain/contracts";
const read = (name: string) =>
  JSON.parse(
    readFileSync(
      new URL("../public/evidence/" + name, import.meta.url),
      "utf8",
    ),
  );
let provider: StaticEvidenceProvider;
const release = "v2026.12";
const ref = (metric_id: string) => ({ release_id: release, metric_id });
beforeEach(() => {
  provider = new StaticEvidenceProvider(async (asset) => read(asset));
});
describe("Publication and investigation boundary", () => {
  it("discovers metadata across topics but returns capabilities only for approved fields", async () => {
    const catalog = await provider.searchMeasures({ release_id: release });
    expect(catalog).toHaveLength(152);
    expect(
      await provider.searchMeasures({
        release_id: release,
        availableOnly: true,
      }),
    ).toHaveLength(6);
    expect(
      (
        await provider.searchMeasures({
          release_id: release,
          text: "tech jobs",
        })
      ).map((m) => m.metric_id),
    ).toContain("information");
    expect(await provider.getCapabilities(ref("od_new"))).toEqual({
      levels: [],
      changes: [],
    });
    const income = await provider.getCapabilities(ref("median_income"));
    expect(income.levels.map((s) => s.year)).toEqual([2024, 2025]);
  });
  it("conforms to every actual ARCH-01 result from the Python reference", async () => {
    const golden = JSON.parse(
      execFileSync(
        "python",
        [
          "-c",
          'import json; from tools.check_architecture import ReferenceResolver, load_cases; r=ReferenceResolver(); print(json.dumps([r.resolve(c["recipe"]) for c in load_cases()]))',
        ],
        { cwd: new URL("../../..", import.meta.url), encoding: "utf8" },
      ),
    ) as Array<Awaited<ReturnType<typeof provider.resolveInvestigation>>>;
    for (const expected of golden) {
      const result = await provider.resolveInvestigation(expected.recipe);
      const normalize = (r: typeof result) => ({
        ...r,
        results: r.results.map(({ reason, ...value }) => value),
      });
      expect(normalize(result)).toEqual(normalize(expected));
    }
  });
  it("round-trips a recipe without losing its version, period or anchor", async () => {
    const recipe = recipeSchema.parse({
      schema: "investigation/v1",
      release_id: release,
      alignment: "native",
      selections: [
        {
          metric_id: "ahe",
          definition_version: 1,
          year: 2026,
          operation: "frozen_percent_change",
          anchor_year: 2022,
        },
      ],
    });
    expect(decodeRecipe(encodeRecipe(recipe))).toEqual(recipe);
    expect(
      await provider.resolveInvestigation(decodeRecipe(encodeRecipe(recipe))!),
    ).toEqual(await provider.resolveInvestigation(recipe));
    expect(() => decodeRecipe("view=not-json")).toThrow();
    expect(() =>
      recipeSchema.parse({
        ...recipe,
        arbitrary_source: "https://example.com",
      }),
    ).toThrow();
  });
  it("rejects a numeric payload in a blocked result or a projection with a withheld endpoint", async () => {
    const pack = read(release + ".json");
    const injected = structuredClone(pack.selections[0]);
    injected.disposition = "blocked";
    expect(() =>
      packSchema.parse({ ...pack, selections: [injected] }),
    ).toThrow();
    const target = pack.selections[0].selection;
    pack.catalog
      .find((m: { metric_id: string }) => m.metric_id === target.metric_id)
      .slots.find((s: { year: number }) => s.year === target.year).disposition =
      "blocked";
    const corrupt = new StaticEvidenceProvider(async (name) =>
      name === "index.json" ? read(name) : pack,
    );
    await expect(
      corrupt.getCapabilities(ref(target.metric_id)),
    ).rejects.toThrow("Unsafe evidence projection");
  });
  it("does not resolve a made-up release, missing year, or a blocked anchor into a nearby value", async () => {
    const base = {
      schema: "investigation/v1",
      release_id: release,
      alignment: "native",
    } as const;
    const recipe: InvestigationRecipe = {
      ...base,
      selections: [
        {
          metric_id: "median_income",
          definition_version: 1,
          year: 2025,
          operation: "frozen_percent_change",
          anchor_year: 2022,
        },
      ],
    };
    expect(
      (await provider.resolveInvestigation(recipe)).results[0],
    ).toMatchObject({ disposition: "withheld", value: null, source_ids: [] });
    expect(
      (
        await provider.resolveInvestigation({
          ...base,
          selections: [
            {
              metric_id: "median_income",
              definition_version: 1,
              year: 2026,
              operation: "level",
            },
          ],
        })
      ).results[0],
    ).toMatchObject({ disposition: "unavailable", value: null });
    await expect(
      provider.resolveInvestigation({ ...recipe, release_id: "v2028.01" }),
    ).rejects.toThrow("Unknown evidence release");
  });
});
