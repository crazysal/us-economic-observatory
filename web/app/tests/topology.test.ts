// @vitest-environment node
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { StaticEvidenceProvider } from "../src/data/provider";
import type { Pack, TopologyLayer } from "../src/domain/contracts";
import {
  defaultLayers,
  layers,
  relationPairs,
  summarizeTopology,
} from "../src/domain/topology";
const read = (asset: string) =>
  JSON.parse(readFileSync("public/evidence/" + asset, "utf8"));
const release = "v2026.12";
const provider = (pack?: Pack) =>
  new StaticEvidenceProvider(async (asset) =>
    asset === "index.json" || !pack ? read(asset) : pack,
  );
it("computes whole-dictionary topology from memberships, independent of clearance", async () => {
  const p = provider(),
    t = (await p.getIndicatorTopology(release))!,
    catalog = await p.searchMeasures({ release_id: release });
  const s = summarizeTopology(catalog, t, defaultLayers);
  expect(s.pairCount).toBe(964);
  expect(s.incidences).toBe(1301);
  expect(s.components.map((c) => c.length)).toEqual([134, 14, 4]);
  expect(s.isolates).toBe(0);
  expect(s.layerCounts).toMatchObject({
    recorded_comparison: 8,
    shared_input: 37,
    hypothesis: 514,
    domain: 742,
    balance_sheet: 8,
  });
  expect(s.components.flat().sort()).toEqual(
    catalog.map((m) => m.metric_id).sort(),
  );
  const cases: [TopologyLayer[], number, number, number, number][] = [
    [[], 0, 152, 1, 152],
    [["recorded_comparison"], 8, 144, 3, 138],
    [["shared_input"], 37, 127, 14, 118],
    [["hypothesis"], 514, 50, 58, 44],
    [["domain"], 742, 16, 18, 0],
    [["balance_sheet"], 8, 146, 3, 142],
    [defaultLayers.filter((x) => x !== "domain"), 533, 42, 73, 37],
    [[...defaultLayers, "balance_sheet"], 964, 3, 134, 0],
  ];
  for (const [enabled, pairs, components, largest, isolates] of cases) {
    const actual = summarizeTopology(catalog, t, enabled);
    expect([
      actual.pairCount,
      actual.components.length,
      actual.components[0]!.length,
      actual.isolates,
    ]).toEqual([pairs, components, largest, isolates]);
  }
  expect(
    summarizeTopology(
      catalog,
      t,
      layers.map((l) => l.id),
    ).pairCount,
  ).toBeGreaterThanOrEqual(964);
  expect(t.recorded_comparison_count).toBe(14);
  expect(t.within_measure_comparison_count).toBe(6);
});
it("separates joint definitions, descriptive comparisons and context; no missing-data exclusion", async () => {
  const p = provider();
  const links = await p.getRelatedIndicators({
    release_id: release,
    metric_id: "real_ahe",
  });
  const joint = links!.relations.find((r) => r.kind === "derivation")!;
  expect(relationPairs(joint)).toEqual([
    ["ahe", "real_ahe"],
    ["cpi", "real_ahe"],
  ]);
  expect(joint.claim_dependencies).toEqual([]);
  const mortgage = await p.getRelatedIndicators({
    release_id: release,
    metric_id: "mortgage",
  });
  expect(mortgage!.groups.length).toBeGreaterThan(0);
  expect(mortgage!.relations[0]).toMatchObject({
    review: "context_candidate",
    claim_dependencies: [],
  });
  expect(
    (await p.getCapabilities({ release_id: release, metric_id: "mortgage" }))
      .levels,
  ).toEqual([]);
  const t = (await p.getIndicatorTopology(release))!;
  expect(t.relations).toHaveLength(8);
  expect(
    t.relations.filter((r) => r.review === "reviewed_comparison"),
  ).toHaveLength(4);
});
it("rejects invalid release, membership, relation role, unreviewed dependency and observation injection", async () => {
  for (const mutate of [
    (p: Pack) => {
      p.topology!.release_id = "v2099.01";
    },
    (p: Pack) => {
      p.topology!.groups[0]!.members[0]!.metric_id = "unknown";
    },
    (p: Pack) => {
      p.topology!.groups[0]!.members.push(p.topology!.groups[0]!.members[0]!);
    },
    (p: Pack) => {
      p.topology!.relations[0]!.participants[0]!.role = "peer";
    },
    (p: Pack) => {
      p.topology!.relations.find(
        (r) => r.claim_dependencies.length,
      )!.claim_dependencies[0]!.selections[0]!.metric_id = "mortgage";
    },
    (p: Pack) => {
      Object.assign(p.topology!.groups[0]!, { value: 123 });
    },
  ]) {
    const pack: Pack = read(release + ".json");
    mutate(pack);
    await expect(
      provider(pack).getIndicatorTopology(release),
    ).rejects.toThrow();
  }
  const legacy: Pack = read(release + ".json");
  delete legacy.topology;
  expect(await provider(legacy).getIndicatorTopology(release)).toBeUndefined();
  expect(
    await provider(legacy).searchMeasures({ release_id: release }),
  ).toHaveLength(152);
});
