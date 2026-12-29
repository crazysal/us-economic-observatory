// @vitest-environment node
import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { StaticEvidenceProvider } from "../src/data/provider";
import { defaultLayers, summarizeTopology } from "../src/domain/topology";
import {
  atlasWitnesses,
  findPath,
  layoutAtlas,
  makeInvestigationTopology,
  neighborhood,
  pairKey,
  projectAtlas,
  readInvestigationTopology,
  relaxAtlas,
  trianglesAt,
} from "../src/domain/atlas";
const release = "v2026.12";
const provider = new StaticEvidenceProvider(async (asset) =>
  JSON.parse(readFileSync("public/evidence/" + asset, "utf8")),
);
const get = async () => {
  const topology = (await provider.getIndicatorTopology(release))!,
    catalog = await provider.searchMeasures({ release_id: release });
  return {
    topology,
    catalog,
    ids: catalog.map((m) => m.metric_id),
    w: atlasWitnesses(topology),
  };
};
it("reprojects A2 without discarding parallel witnesses or creating spurious derivation edges", async () => {
  const { catalog, topology, ids, w } = await get();
  for (const layers of [
    defaultLayers,
    ["domain"],
    ["shared_input"],
    [],
    ["reviewed"],
    ["hypothesis", "recorded_comparison", "balance_sheet"],
  ] as const) {
    const graph = projectAtlas(
        ids,
        w.filter((x) => (layers as readonly string[]).includes(x.layer)),
      ),
      a2 = summarizeTopology(catalog, topology, [...layers]);
    expect(graph.pairs.size).toBe(a2.pairCount);
    expect(graph.components.map((c) => c.length)).toEqual(
      a2.components.map((c) => c.length),
    );
  }
  const joint = w.find((x) => x.key === "relation:real-pay-definition")!;
  const graph = projectAtlas(ids, [joint]);
  expect(graph.pairs.has(pairKey("ahe", "cpi"))).toBe(false);
  expect(findPath(graph, "ahe", "cpi")).toEqual(["ahe", "real_ahe", "cpi"]);
  expect(neighborhood(graph, "ahe", 2)).toEqual(["ahe", "real_ahe", "cpi"]);
  expect(trianglesAt(graph, "ahe")).toEqual([]);
  const multiple = projectAtlas(ids, w).pairs.get(pairKey("ahe", "cpi"))!;
  expect(multiple.witnesses.some((x) => x.key === "relation:pay-prices")).toBe(
    true,
  );
  const parallel = projectAtlas(ids, w).pairs.get(pairKey("ahe", "real_ahe"))!;
  expect(parallel.witnesses.map((x) => x.layer)).toEqual(
    expect.arrayContaining(["domain", "shared_input", "reviewed"]),
  );
  expect(
    parallel.witnesses.some((x) => x.key === "relation:real-pay-definition"),
  ).toBe(true);
});
it("isolates disconnected nodes and adds user hypotheses as distinct, reversible witnesses", async () => {
  const { topology, ids, catalog } = await get();
  const h = {
    id: "h1",
    from: "ahe",
    to: "mortgage",
    label: "Investigate a possible link",
    directed: true,
  };
  const blank = projectAtlas(ids, []);
  expect(blank.components).toHaveLength(152);
  expect(findPath(blank, h.from, h.to)).toBeNull();
  const overlay = atlasWitnesses(topology, [h]).filter(
    (w) => w.type === "local",
  );
  const graph = projectAtlas(ids, overlay);
  expect(findPath(graph, h.from, h.to)).toEqual([h.from, h.to]);
  expect(graph.pairs.get(pairKey(h.from, h.to))!.witnesses[0]!.type).toBe(
    "local",
  );
  const snapshot = makeInvestigationTopology(
    release,
    catalog,
    [h.from, h.to],
    overlay,
    [h],
  )!;
  expect(snapshot.nodes.map((n) => n.metric_id)).toEqual(["ahe", "mortgage"]);
  expect(snapshot.witnesses).toEqual([]);
  expect(snapshot.hypotheses).toEqual([h]);
  const q = new URLSearchParams({ graph: JSON.stringify(snapshot) });
  expect(
    readInvestigationTopology(q.toString(), release, catalog, topology),
  ).toEqual(snapshot);
  expect(Object.keys(snapshot)).not.toContain("selections");
});
it("rejects forged, foreign-release and partial joint topology references", async () => {
  const { topology, catalog, w } = await get();
  const valid = makeInvestigationTopology(
    release,
    catalog,
    ["ahe", "cpi", "real_ahe"],
    w,
    [],
  )!;
  expect(valid.witnesses).toContain("relation:real-pay-definition");
  const partial = makeInvestigationTopology(
    release,
    catalog,
    ["ahe", "cpi"],
    w,
    [],
  )!;
  expect(partial.witnesses).not.toContain("relation:real-pay-definition");
  for (const input of [
    { ...valid, release_id: "v2099.01" },
    { ...valid, nodes: [{ metric_id: "forged", definition_version: 1 }] },
    { ...valid, witnesses: ["relation:fake"] },
    { ...partial, witnesses: ["relation:real-pay-definition"] },
    {
      ...valid,
      hypotheses: [
        {
          id: "h1",
          from: "ahe",
          to: "mortgage",
          label: "not selected",
          directed: false,
        },
      ],
    },
    { ...valid, selections: [{ year: 2026, value: 123 }] },
  ]) {
    expect(() =>
      readInvestigationTopology(
        new URLSearchParams({ graph: JSON.stringify(input) }).toString(),
        release,
        catalog,
        topology,
      ),
    ).toThrow();
  }
});
it("lays out all catalog nodes in a deterministic bounded relaxation and identifies a structural triangle", async () => {
  const { catalog, ids, w } = await get();
  const layout = layoutAtlas(
    [...new Set(catalog.map((m) => m.domain))].map((d) => ({
      key: d,
      label: d,
      members: catalog.filter((m) => m.domain === d).map((m) => m.metric_id),
    })),
  );
  expect(Object.keys(layout.positions)).toHaveLength(152);
  const graph = projectAtlas(
    ids,
    w.filter((x) => x.layer === "domain"),
  );
  expect(trianglesAt(graph, "ahe").length).toBeGreaterThan(0);
  const relaxed = relaxAtlas(layout, graph);
  expect(Object.keys(relaxed.positions)).toHaveLength(152);
  expect(
    Object.values(relaxed.positions).every(
      (p) => Number.isFinite(p.x) && Number.isFinite(p.y),
    ),
  ).toBe(true);
  expect(relaxAtlas(layout, graph)).toEqual(relaxed);
  expect(relaxed.positions).not.toEqual(layout.positions);
});
