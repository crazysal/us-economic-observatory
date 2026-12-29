import {
  selectionKey,
  type IndicatorTopology,
  type IndicatorRelation,
  type Measure,
  type Pack,
  type TopologyLayer,
} from "./contracts";

export const layers: {
  id: TopologyLayer;
  label: string;
  description: string;
}[] = [
  {
    id: "recorded_comparison",
    label: "Recorded comparisons",
    description:
      "Indicators paired in a research comparison. No comparison result is released by this layer.",
  },
  {
    id: "shared_input",
    label: "Shared research inputs",
    description:
      "Definitions share the same literal chapter-qualified input; not inferred equivalence or correlation.",
  },
  {
    id: "hypothesis",
    label: "Research questions",
    description:
      "Indicators investigated within the same research question, not evidence that the hypothesis is true.",
  },
  {
    id: "domain",
    label: "Domain membership",
    description:
      "Indicators in the same catalog domain. A topic grouping, not a statistical relationship.",
  },
  {
    id: "balance_sheet",
    label: "Balance sheet sectors",
    description:
      "Indicators listed under a shared sector. Do not add them or infer counterparty exposure.",
  },
  {
    id: "reviewed",
    label: "Curated relationships",
    description:
      "Explicit definitions, reviewed descriptive comparisons and labeled context candidates. Inspect their individual limits.",
  },
];
export const defaultLayers = layers.slice(0, 4).map((l) => l.id);
export function relationPairs(relation: IndicatorRelation): [string, string][] {
  if (relation.kind === "derivation") {
    const output = relation.participants.find((p) => p.role === "output")!;
    return relation.participants
      .filter((p) => p.role !== "output")
      .map((p) => [p.metric_id, output.metric_id]);
  }
  return [
    [relation.participants[0]!.metric_id, relation.participants[1]!.metric_id],
  ];
}
const pairs = (ids: string[]): [string, string][] =>
  ids.flatMap((a, i) =>
    ids.slice(i + 1).map((b) => [a, b] as [string, string]),
  );
const key = (a: string, b: string) => JSON.stringify([a, b].sort());
export function summarizeTopology(
  catalog: Measure[],
  topology: IndicatorTopology,
  enabled: readonly TopologyLayer[],
) {
  const ids = catalog.map((m) => m.metric_id);
  const perLayer = new Map(
    layers.map((l) => [l.id, new Map<string, [string, string]>()]),
  );
  for (const g of topology.groups)
    for (const [a, b] of pairs(g.members.map((m) => m.metric_id)))
      perLayer.get(g.kind)!.set(key(a, b), [a, b]);
  for (const r of topology.relations)
    for (const [a, b] of relationPairs(r))
      perLayer.get("reviewed")!.set(key(a, b), [a, b]);
  const union = new Map<string, [string, string]>();
  let incidences = 0;
  for (const kind of new Set(enabled)) {
    const entries = perLayer.get(kind)!;
    incidences += entries.size;
    for (const [k, pair] of entries) union.set(k, pair);
  }
  const neighbors = new Map(ids.map((id) => [id, new Set<string>()]));
  for (const [a, b] of union.values()) {
    neighbors.get(a)!.add(b);
    neighbors.get(b)!.add(a);
  }
  const unseen = new Set(ids.sort()),
    components: string[][] = [];
  while (unseen.size) {
    const first = unseen.values().next().value!;
    const component = [first];
    unseen.delete(first);
    for (let i = 0; i < component.length; i++) {
      for (const neighbor of neighbors.get(component[i]!)!) {
        if (unseen.delete(neighbor)) component.push(neighbor);
      }
    }
    components.push(component.sort());
  }
  components.sort((a, b) => b.length - a.length || a[0]!.localeCompare(b[0]!));
  return {
    pairCount: union.size,
    incidences,
    components,
    isolates: components.filter((c) => c.length === 1).length,
    neighbors,
    layerCounts: Object.fromEntries(
      layers.map((l) => [l.id, perLayer.get(l.id)!.size]),
    ),
  };
}
export function connectionsFor(topology: IndicatorTopology, id: string) {
  return {
    groups: topology.groups.filter((g) =>
      g.members.some((m) => m.metric_id === id),
    ),
    relations: topology.relations.filter((r) =>
      r.participants.some((p) => p.metric_id === id),
    ),
  };
}
export function validateTopology(pack: Pack) {
  const t = pack.topology;
  if (!t) return;
  const fail = () => {
    throw new Error("Unsafe indicator topology");
  };
  const known = new Map(pack.catalog.map((m) => [m.metric_id, m]));
  const allowed = new Set(
    pack.selections.map((r) => selectionKey(r.selection)),
  );
  const cleared = new Set(
    pack.selections
      .filter((r) => r.selection.operation === "level")
      .map((r) => r.selection.metric_id),
  );
  const validRefs = (
    refs: { metric_id: string; definition_version: number }[],
  ) =>
    new Set(refs.map((r) => r.metric_id)).size === refs.length &&
    refs.every(
      (r) =>
        known.get(r.metric_id)?.definition_version === r.definition_version,
    );
  if (
    t.release_id !== pack.release_id ||
    known.has("topology") ||
    new Set(t.groups.map((g) => g.id)).size !== t.groups.length ||
    new Set(t.relations.map((r) => r.id)).size !== t.relations.length
  )
    fail();
  const domainMembers: string[] = [];
  const domainLabels = new Set<string>();
  for (const g of t.groups) {
    if (
      !validRefs(g.members) ||
      (g.kind !== "domain" && g.members.length < 2) ||
      (g.kind === "recorded_comparison" && g.members.length !== 2)
    )
      fail();
    if (g.kind === "domain") {
      if (domainLabels.has(g.label)) fail();
      domainLabels.add(g.label);
      if (g.members.some((m) => known.get(m.metric_id)?.domain !== g.label))
        fail();
      domainMembers.push(...g.members.map((m) => m.metric_id));
    }
  }
  if (
    domainMembers.length !== known.size ||
    new Set(domainMembers).size !== known.size ||
    t.recorded_comparison_count !==
      t.within_measure_comparison_count +
        t.groups.filter((g) => g.kind === "recorded_comparison").length
  )
    fail();
  for (const r of t.relations) {
    const expected =
      r.kind === "derivation"
        ? ["denominator", "numerator", "output"]
        : r.kind === "component"
          ? ["component", "whole"]
          : ["peer", "peer"];
    const correctReview =
      r.kind === "derivation" || r.kind === "component"
        ? "definition"
        : r.kind === "context"
          ? "context_candidate"
          : "reviewed_comparison";
    if (
      !validRefs(r.participants) ||
      r.participants
        .map((p) => p.role)
        .sort()
        .join() !== expected.join() ||
      r.review !== correctReview ||
      (r.review === "reviewed_comparison") !== !!r.claim_dependencies.length ||
      (r.review !== "context_candidate" &&
        r.participants.some((p) => !cleared.has(p.metric_id))) ||
      new Set(r.claim_dependencies.map((d) => d.claim_id)).size !==
        r.claim_dependencies.length ||
      r.claim_dependencies.some(
        (d) =>
          new Set(d.selections.map(selectionKey)).size !==
            d.selections.length ||
          d.selections.some((s) => !allowed.has(selectionKey(s))),
      ) ||
      (r.claim_dependencies.length > 0 &&
        r.participants.some(
          (p) =>
            !r.claim_dependencies.some((d) =>
              d.selections.some((s) => s.metric_id === p.metric_id),
            ),
        ))
    )
      fail();
  }
}
