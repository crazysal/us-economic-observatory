import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { StaticEvidenceProvider } from "../src/data/provider";
import {
  compose,
  removeSelection,
  sameRecipe,
} from "../src/domain/composition";
import { decodeRecipe, encodeRecipe } from "../src/domain/recipe";
import { investigationExport, investigationCsv } from "../src/domain/export";
import { loadInvestigation } from "../src/features/explorer/loadInvestigation";

const provider = new StaticEvidenceProvider(async (asset) =>
  JSON.parse(readFileSync("public/evidence/" + asset, "utf8")),
);
const release = "v2026.12";

it("curated recipes are cleared, independently editable and round-trip without mutation", async () => {
  const content = await provider.getContent(release);
  expect(content.investigations.length).toBeGreaterThan(2);
  for (const item of content.investigations) {
    const r = await provider.resolveInvestigation(item.recipe);
    expect(r.results.every((x) => x.disposition === "allow")).toBe(true);
    expect(r.results.map((x) => x.selection)).toEqual(item.recipe.selections);
    expect(
      sameRecipe(decodeRecipe(encodeRecipe(item.recipe))!, item.recipe),
    ).toBe(true);
  }
  const original = content.investigations[0]!.recipe;
  const different = {
    ...original.selections[0]!,
    operation: "frozen_percent_change" as const,
    anchor_year: 2022,
  };
  const edited = compose(original, release, different, 0);
  expect(edited.selections.slice(1)).toEqual(original.selections.slice(1));
  expect((await provider.resolveInvestigation(edited)).alignment_status).toBe(
    "incompatible_periods",
  );
  expect(() => compose(edited, release, different)).toThrow("already selected");
  const appended = compose(edited, release, original.selections[0]!);
  expect(removeSelection(appended, 3)).toEqual(edited);
  expect(
    removeSelection(removeSelection(removeSelection(edited, 2)!, 1)!, 0),
  ).toBeNull();
});

it("exports requested values only, retains denial, verifies provenance and avoids history leakage", async () => {
  const content = await provider.getContent(release);
  const recipe = compose(content.investigations[0]!.recipe, release, {
    metric_id: "od_new",
    definition_version: 1,
    year: 2026,
    operation: "level",
  });
  const view = await loadInvestigation(provider, recipe);
  const sources = view.details.flatMap((d) => d.sources),
    measures = view.details.map((d) => d.measure);
  const housing = await loadInvestigation(
    provider,
    content.investigations[2]!.recipe,
  );
  sources.push(...housing.details.flatMap((d) => d.sources));
  const data = investigationExport(view.resolved, measures, sources);
  expect(data.selections).toHaveLength(4);
  expect(data.alignment_status).toBe("incomplete");
  expect(data.selections[3]).toMatchObject({
    disposition: "not_reviewed",
    value: null,
    period: null,
    definition: null,
    source_ids: [],
  });
  expect(data.sources.length).toBeLessThan(
    new Set(sources.map((s) => s.id)).size,
  );
  expect(data.sources.map((s) => s.id).sort()).toEqual(
    [...new Set(data.selections.flatMap((s) => s.source_ids))].sort(),
  );
  expect(investigationCsv(data)).toContain('"not_reviewed"');
  expect(() => investigationExport(view.resolved, measures, [])).toThrow(
    "source missing",
  );
  const corrupt = structuredClone(view.resolved);
  corrupt.results[3]!.value = 42;
  expect(() => investigationExport(corrupt, measures, sources)).toThrow(
    "Denied result contains evidence",
  );
});
