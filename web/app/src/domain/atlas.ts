import { z } from "zod";
import type { IndicatorTopology, Measure, TopologyLayer } from "./contracts";
import { relationPairs } from "./topology";

export type AtlasLayer = TopologyLayer | "hypothesis_local";
export type Pair = readonly [string, string];
export type Point = { x: number; y: number };
const id = z.string().min(1).max(150);
export const hypothesisSchema = z
  .strictObject({
    id: z
      .string()
      .regex(/^h[0-9]+$/)
      .max(24),
    from: id,
    to: id,
    label: z.string().trim().min(1).max(120),
    directed: z.boolean(),
  })
  .refine((h) => h.from !== h.to, "Choose two distinct indicators");
export type DraftHypothesis = z.infer<typeof hypothesisSchema>;
const draftSchema = z.strictObject({
  schema: z.literal("investigation-topology/v1"),
  release_id: z.string().regex(/^v\d{4}\.\d{2}(?:\.\d+)?$/),
  nodes: z
    .array(z.strictObject({ metric_id: id, definition_version: z.literal(1) }))
    .min(1)
    .max(512),
  witnesses: z.array(z.string().min(1).max(320)).max(2048),
  hypotheses: z.array(hypothesisSchema).max(48),
});
export type InvestigationTopology = z.infer<typeof draftSchema>;
type Group = IndicatorTopology["groups"][number];
type Relation = IndicatorTopology["relations"][number];
export type Witness =
  | {
      key: string;
      layer: TopologyLayer;
      type: "group";
      label: string;
      members: string[];
      group: Group;
    }
  | {
      key: string;
      layer: "reviewed";
      type: "relation";
      label: string;
      members: string[];
      relation: Relation;
    }
  | {
      key: string;
      layer: "hypothesis_local";
      type: "local";
      label: string;
      members: string[];
      hypothesis: DraftHypothesis;
    };

export function atlasWitnesses(
  topology: IndicatorTopology,
  user: DraftHypothesis[] = [],
): Witness[] {
  return [
    ...topology.groups.map((g) => ({
      key: "group:" + g.id,
      layer: g.kind,
      type: "group" as const,
      label: g.label,
      members: g.members.map((m) => m.metric_id),
      group: g,
    })),
    ...topology.relations.map((r) => ({
      key: "relation:" + r.id,
      layer: "reviewed" as const,
      type: "relation" as const,
      label: r.label,
      members: r.participants.map((p) => p.metric_id),
      relation: r,
    })),
    ...user.map((h) => ({
      key: "local:" + h.id,
      layer: "hypothesis_local" as const,
      type: "local" as const,
      label: h.label,
      members: [h.from, h.to],
      hypothesis: h,
    })),
  ];
}
export function witnessPairs(w: Witness): Pair[] {
  if (w.type === "relation") return relationPairs(w.relation);
  return w.members.flatMap((a, i) =>
    w.members.slice(i + 1).map((b) => [a, b] as const),
  );
}
export function pairKey(a: string, b: string) {
  return JSON.stringify([a, b].sort());
}
export type ProjectedPair = {
  key: string;
  a: string;
  b: string;
  witnesses: Witness[];
};
export function projectAtlas(
  ids: readonly string[],
  witnesses: readonly Witness[],
) {
  const known = new Set(ids);
  const pairs = new Map<string, ProjectedPair>();
  const adjacency = new Map(ids.map((id) => [id, new Set<string>()]));
  for (const w of witnesses)
    for (const [a, b] of witnessPairs(w)) {
      if (!known.has(a) || !known.has(b) || a === b) continue;
      const k = pairKey(a, b);
      if (!pairs.has(k)) pairs.set(k, { key: k, a, b, witnesses: [] });
      pairs.get(k)!.witnesses.push(w);
      adjacency.get(a)!.add(b);
      adjacency.get(b)!.add(a);
    }
  const unseen = new Set([...known].sort()),
    components: string[][] = [];
  while (unseen.size) {
    const first = unseen.values().next().value!;
    const c = [first];
    unseen.delete(first);
    for (let i = 0; i < c.length; i++)
      for (const n of adjacency.get(c[i]!)!) if (unseen.delete(n)) c.push(n);
    components.push(c.sort());
  }
  components.sort((a, b) => b.length - a.length || a[0]!.localeCompare(b[0]!));
  return { pairs, adjacency, components };
}
export type Projection = ReturnType<typeof projectAtlas>;
export function neighborhood(graph: Projection, root: string, hops: number) {
  if (!graph.adjacency.has(root)) return [];
  const visited = new Set([root]);
  let frontier = [root];
  for (let i = 0; i < hops; i++) {
    const next: string[] = [];
    for (const a of frontier)
      for (const b of graph.adjacency.get(a) ?? [])
        if (!visited.has(b)) {
          visited.add(b);
          next.push(b);
        }
    frontier = next;
  }
  return [...visited];
}
export function findPath(
  graph: Projection,
  from: string,
  to: string,
): string[] | null {
  if (!graph.adjacency.has(from) || !graph.adjacency.has(to)) return null;
  const queue = [from],
    prev = new Map<string, string | null>([[from, null]]);
  for (let i = 0; i < queue.length; i++) {
    const a = queue[i]!;
    if (a === to) {
      const path: string[] = [];
      let at: string | null = to;
      while (at !== null) {
        path.push(at);
        at = prev.get(at)!;
      }
      return path.reverse();
    }
    for (const b of [...graph.adjacency.get(a)!].sort())
      if (!prev.has(b)) {
        prev.set(b, a);
        queue.push(b);
      }
  }
  return null;
}
export function trianglesAt(graph: Projection, root: string) {
  const neighbors = [...(graph.adjacency.get(root) ?? [])].sort();
  return neighbors.flatMap((a, i) =>
    neighbors
      .slice(i + 1)
      .filter((b) => graph.pairs.has(pairKey(a, b)))
      .map((b) => [root, a, b]),
  );
}
export function makeInvestigationTopology(
  release_id: string,
  catalog: Measure[],
  ids: string[],
  active: Witness[],
  hypotheses: DraftHypothesis[],
): InvestigationTopology | null {
  if (!ids.length) return null;
  const known = new Map(catalog.map((m) => [m.metric_id, m]));
  const selected = new Set(ids);
  return draftSchema.parse({
    schema: "investigation-topology/v1",
    release_id,
    nodes: ids.map((id) => ({
      metric_id: id,
      definition_version: known.get(id)!.definition_version,
    })),
    witnesses: active
      .filter((w) =>
        w.type === "group"
          ? w.members.filter((id) => selected.has(id)).length >= 2
          : w.type === "relation" && w.members.every((id) => selected.has(id)),
      )
      .map((w) => w.key),
    hypotheses: hypotheses.filter(
      (h) => selected.has(h.from) && selected.has(h.to),
    ),
  });
}
export function readInvestigationTopology(
  search: string,
  release: string,
  catalog: Measure[],
  topology: IndicatorTopology,
): InvestigationTopology | null {
  const raw = new URLSearchParams(search).get("graph");
  if (raw === null) return null;
  if (raw.length > 65000) throw new Error("Graph link is too large");
  const draft = draftSchema.parse(JSON.parse(raw));
  const known = new Map(
    catalog.map((m) => [m.metric_id, m.definition_version]),
  );
  const selected = new Set(draft.nodes.map((m) => m.metric_id));
  if (
    draft.release_id !== release ||
    topology.release_id !== release ||
    selected.size !== draft.nodes.length ||
    draft.nodes.some((m) => known.get(m.metric_id) !== m.definition_version) ||
    new Set(draft.witnesses).size !== draft.witnesses.length ||
    new Set(draft.hypotheses.map((h) => h.id)).size !==
      draft.hypotheses.length ||
    draft.hypotheses.some((h) => !selected.has(h.from) || !selected.has(h.to))
  )
    throw new Error("Invalid investigation topology");
  const available = new Map(atlasWitnesses(topology).map((w) => [w.key, w]));
  for (const key of draft.witnesses) {
    const w = available.get(key);
    if (
      !w ||
      (w.type === "group"
        ? w.members.filter((id) => selected.has(id)).length < 2
        : !w.members.every((id) => selected.has(id)))
    )
      throw new Error("Invalid relationship reference");
  }
  return draft;
}

export type AtlasBounds = {
  key: string;
  label: string;
  x: number;
  y: number;
  w: number;
  h: number;
};
export function layoutAtlas(
  groups: { key: string; label: string; members: string[] }[],
) {
  const width = 1200,
    margin = 16,
    positions: Record<string, Point> = {},
    bounds: AtlasBounds[] = [];
  let x = margin,
    y = margin,
    rowHeight = 0;
  for (const g of groups.filter((g) => g.members.length)) {
    const cols = Math.min(
      12,
      Math.max(3, Math.ceil(Math.sqrt(g.members.length * 1.5))),
    );
    const w = Math.max(205, cols * 46 + 36),
      h = Math.max(87, Math.ceil(g.members.length / cols) * 42 + 51);
    if (x + w > width - margin && x > margin) {
      x = margin;
      y += rowHeight + 14;
      rowHeight = 0;
    }
    bounds.push({ key: g.key, label: g.label, x, y, w, h });
    g.members.forEach((id, i) => {
      positions[id] = {
        x: x + 25 + ((i % cols) * (w - 50)) / (cols - 1),
        y: y + 47 + Math.floor(i / cols) * 42,
      };
    });
    x += w + 14;
    rowHeight = Math.max(rowHeight, h);
  }
  return {
    width,
    height: Math.max(360, y + rowHeight + margin),
    positions,
    bounds,
  };
}
export function graphRelease(search: string): string | undefined {
  const raw = new URLSearchParams(search).get("graph");
  if (!raw || raw.length > 65000) return undefined;
  try {
    const parsed = draftSchema.safeParse(JSON.parse(raw));
    return parsed.success ? parsed.data.release_id : undefined;
  } catch {
    return undefined;
  }
}

// Deterministic, unweighted connectivity relaxation. Not statistical clustering.
export function relaxAtlas(
  layout: ReturnType<typeof layoutAtlas>,
  graph: Projection,
) {
  const ids = [...graph.adjacency.keys()].sort(),
    pts = ids.map((id) => ({ ...layout.positions[id]! }));
  const index = new Map(ids.map((id, i) => [id, i]));
  const edges = [...graph.pairs.values()].map(
    (p) => [index.get(p.a)!, index.get(p.b)!] as const,
  );
  if (!ids.length) return layout;
  for (let step = 0; step < 70; step++) {
    const force = pts.map(() => ({ x: 0, y: 0 }));
    for (let i = 0; i < pts.length; i++)
      for (let j = i + 1; j < pts.length; j++) {
        const a = pts[i]!,
          b = pts[j]!,
          dx = a.x - b.x || 0.01,
          dy = a.y - b.y || 0.01,
          dist = Math.max(4, Math.hypot(dx, dy)),
          f = 2600 / (dist * dist);
        force[i]!.x += (dx / dist) * f;
        force[i]!.y += (dy / dist) * f;
        force[j]!.x -= (dx / dist) * f;
        force[j]!.y -= (dy / dist) * f;
      }
    for (const [i, j] of edges) {
      const a = pts[i]!,
        b = pts[j]!,
        dx = b.x - a.x,
        dy = b.y - a.y,
        d = Math.max(1, Math.hypot(dx, dy)),
        f = (d - 55) * 0.025;
      force[i]!.x += (dx / d) * f;
      force[i]!.y += (dy / d) * f;
      force[j]!.x -= (dx / d) * f;
      force[j]!.y -= (dy / d) * f;
    }
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i]!,
        f = force[i]!,
        speed = Math.max(0.8, 7 * (1 - step / 70));
      f.x += (600 - p.x) * 0.0005;
      f.y += (360 - p.y) * 0.0005;
      p.x += Math.max(-speed, Math.min(speed, f.x));
      p.y += Math.max(-speed, Math.min(speed, f.y));
    }
  }
  return {
    ...layout,
    bounds: [],
    positions: Object.fromEntries(ids.map((id, i) => [id, pts[i]!])),
  };
}
