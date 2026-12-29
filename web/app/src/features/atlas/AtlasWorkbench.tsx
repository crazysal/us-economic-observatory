import { useEffect, useMemo, useState, type RefObject } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import type {
  Content,
  IndicatorTopology,
  InvestigationRecipe,
  Measure,
  Release,
} from "../../domain/contracts";
import { defaultLayers, layers } from "../../domain/topology";
import { searchRank } from "../../domain/indicatorSearch";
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
  hypothesisSchema,
  type AtlasLayer,
  type DraftHypothesis,
  type Witness,
} from "../../domain/atlas";
import { AtlasCanvas, witnessColor } from "./AtlasCanvas";
import { RelationCard } from "../indicators/TopologyExplorer";
const sourceRoot =
  "https://github.com/crazysal/us-economic-observatory/blob/4cdb6d7ebd4b6c1a7848d9219132e33e363c9601/research/";
const layerList = [
  ...layers,
  {
    id: "hypothesis_local" as const,
    label: "Your hypotheses",
    description: "Unreviewed exploratory connections you create; not evidence.",
  },
];
const initialLayers: AtlasLayer[] = [
  ...defaultLayers,
  "reviewed",
  "hypothesis_local",
];
const relationKinds = [
  "derivation",
  "component",
  "benchmark",
  "contrast",
  "context",
] as const;
const kindNames: Record<string, string> = {
  derivation: "Joint definition",
  component: "Component of",
  benchmark: "Descriptive benchmark",
  contrast: "Descriptive contrast",
  context: "Context candidate",
};
const groupSources: Record<string, string> = {
  domain: "metrics.csv",
  shared_input: "metrics.csv",
  hypothesis: "hypotheses.csv",
  recorded_comparison: "relationships.csv",
  balance_sheet: "balance_sheet_catalog.csv",
};
const hasData = (m: Measure) => m.slots.some((s) => s.disposition === "allow");
const availability = (m: Measure) =>
  hasData(m)
    ? "Data available"
    : m.slots.some((s) => s.disposition === "reference_only")
      ? "Reference only"
      : m.slots.some((s) => s.disposition === "withheld")
        ? "Withheld"
        : m.slots.some((s) => s.disposition === "blocked")
          ? "Not cleared"
          : m.slots.some((s) => s.disposition === "not_reviewed")
            ? "Not yet reviewed"
            : "Metadata only";
export function atlasLink(release: string, search: string, focus?: string) {
  const q = new URLSearchParams(search);
  for (const k of [...q.keys()])
    if (!["view", "graph", "layers"].includes(k)) q.delete(k);
  if (focus) q.set("focus", focus);
  return {
    pathname: "/indicators/" + release + "/atlas",
    search: q.toString(),
  };
}
type Props = {
  topology: IndicatorTopology;
  catalog: Measure[];
  content: Content;
  release: Release;
  context?: InvestigationRecipe;
  heading: RefObject<HTMLHeadingElement | null>;
};
type Scope =
  | "all"
  | "domain"
  | "component"
  | "neighborhood"
  | "selected"
  | "path"
  | "motif";
type Inspection =
  | { kind: "node"; id: string }
  | { kind: "witness"; id: string }
  | { kind: "pair"; a: string; b: string };
const stableUnique = (ids: string[]) => [...new Set(ids)];
export function AtlasWorkbench({
  topology,
  catalog,
  content,
  release,
  context,
  heading,
}: Props) {
  const location = useLocation(),
    navigate = useNavigate();
  const [initial] = useState(() => {
    const q = new URLSearchParams(location.search),
      focus = q.get("focus") ?? "";
    try {
      return {
        draft: readInvestigationTopology(
          location.search,
          release.release_id,
          catalog,
          topology,
        ),
        focus,
        error: "",
      };
    } catch {
      return {
        draft: null,
        focus,
        error:
          "This graph selection link is invalid for the installed release. The catalog is still available.",
      };
    }
  });
  const names = useMemo(
    () =>
      Object.fromEntries(
        catalog.map((m) => [
          m.metric_id,
          content.indicator_guide?.profiles[m.metric_id]?.title ?? m.label,
        ]),
      ),
    [catalog, content],
  );
  const byId = useMemo(
    () => new Map(catalog.map((m) => [m.metric_id, m])),
    [catalog],
  );
  const allIds = useMemo(() => catalog.map((m) => m.metric_id), [catalog]);
  const available = useMemo(
    () => new Set(catalog.filter(hasData).map((m) => m.metric_id)),
    [catalog],
  );
  const domains = useMemo(
    () => [...new Set(catalog.map((m) => m.domain))].sort(),
    [catalog],
  );
  const [enabled, setEnabled] = useState<AtlasLayer[]>(() => {
    const raw = new URLSearchParams(location.search).get("layers");
    return raw === null
      ? initial.draft
        ? (stableUnique([
            ...initialLayers,
            ...atlasWitnesses(topology)
              .filter((w) => initial.draft!.witnesses.includes(w.key))
              .map((w) => w.layer),
          ]) as AtlasLayer[])
        : initialLayers
      : layerList.map((l) => l.id).filter((id) => raw.split(",").includes(id));
  });
  const [curatedKinds, setCuratedKinds] = useState<string[]>([
    ...relationKinds,
  ]);
  const [hypotheses, setHypotheses] = useState<DraftHypothesis[]>(
    initial.draft?.hypotheses ?? [],
  );
  const [selected, setSelected] = useState<string[]>(
    initial.draft?.nodes.map((m) => m.metric_id) ?? [],
  );
  const [hiddenWitnesses, setHiddenWitnesses] = useState<string[]>(() => {
    // When reopening a transferred graph, keep excluded native witnesses excluded
    // within its current selection. The entire catalog remains explorable.
    if (!initial.draft) return [];
    const chosen = new Set(initial.draft.nodes.map((m) => m.metric_id));
    return atlasWitnesses(topology)
      .filter(
        (w) =>
          (w.type === "group"
            ? w.members.filter((id) => chosen.has(id)).length >= 2
            : w.members.every((id) => chosen.has(id))) &&
          !initial.draft!.witnesses.includes(w.key),
      )
      .map((w) => w.key);
  });
  const [hiddenNodes, setHiddenNodes] = useState<string[]>([]);
  const [extra, setExtra] = useState<string[]>([]);
  const [scope, setScope] = useState<Scope>(initial.draft ? "selected" : "all");
  const [focus, setFocus] = useState(
    byId.has(initial.focus) ? initial.focus : "",
  );
  const [inspection, setInspection] = useState<Inspection | undefined>(
    byId.has(initial.focus) ? { kind: "node", id: initial.focus } : undefined,
  );
  const [domain, setDomain] = useState(domains[0] ?? "");
  const [componentAnchor, setComponentAnchor] = useState("");
  const [hops, setHops] = useState(1);
  const [root, setRoot] = useState(
    byId.has(initial.focus) ? initial.focus : "",
  );
  const [nodeFilter, setNodeFilter] = useState("all");
  const [grouped, setGrouped] = useState(true);
  const [layoutMode, setLayoutMode] = useState("domain");
  const [query, setQuery] = useState("");
  const [searchId, setSearchId] = useState("");
  const [pathFrom, setPathFrom] = useState("");
  const [pathTo, setPathTo] = useState("");
  const [pathRequested, setPathRequested] = useState(false);
  const [motif, setMotif] = useState<string[]>([]);
  const [showMotifs, setShowMotifs] = useState(false);
  const [listLimit, setListLimit] = useState(18);
  const [notice, setNotice] = useState(initial.error);
  const [form, setForm] = useState({
    id: "",
    from: "",
    to: "",
    label: "",
    directed: false,
  });
  const [editOpen, setEditOpen] = useState(false);
  const [mobileControls, setMobileControls] = useState(false);
  const [canvasVersion, setCanvasVersion] = useState(0);
  const allWitnesses = useMemo(
    () => atlasWitnesses(topology, hypotheses),
    [topology, hypotheses],
  );
  const active = useMemo(
    () =>
      allWitnesses.filter(
        (w) =>
          enabled.includes(w.layer) &&
          !hiddenWitnesses.includes(w.key) &&
          (w.type !== "relation" || curatedKinds.includes(w.relation.kind)),
      ),
    [allWitnesses, enabled, hiddenWitnesses, curatedKinds],
  );
  const fullGraph = useMemo(
    () => projectAtlas(allIds, active),
    [allIds, active],
  );
  const path = useMemo(
    () => (pathRequested ? findPath(fullGraph, pathFrom, pathTo) : null),
    [pathRequested, fullGraph, pathFrom, pathTo],
  );
  const component =
    fullGraph.components.find((c) => c.includes(componentAnchor)) ??
    fullGraph.components[0] ??
    [];
  const scopeIds =
    scope === "domain"
      ? catalog.filter((m) => m.domain === domain).map((m) => m.metric_id)
      : scope === "component"
        ? component
        : scope === "neighborhood"
          ? neighborhood(fullGraph, root, hops)
          : scope === "selected"
            ? selected
            : scope === "path"
              ? (path ??
                stableUnique([pathFrom, pathTo].filter((id) => byId.has(id))))
              : scope === "motif"
                ? motif
                : allIds;
  const visibleIds = useMemo(
    () =>
      stableUnique([
        ...scopeIds.filter(
          (id) =>
            !hiddenNodes.includes(id) &&
            (nodeFilter === "all" ||
              (nodeFilter === "cleared") === available.has(id)),
        ),
        ...extra.filter(
          (id) =>
            !hiddenNodes.includes(id) &&
            (nodeFilter === "all" ||
              (nodeFilter === "cleared") === available.has(id)),
        ),
      ]),
    [scopeIds, hiddenNodes, nodeFilter, available, extra],
  );
  const visibleGraph = useMemo(
    () => projectAtlas(visibleIds, active),
    [visibleIds, active],
  );
  const layoutGroups =
    layoutMode !== "component"
      ? domains.map((d) => ({
          key: d,
          label: d,
          members: catalog
            .filter((m) => m.domain === d)
            .map((m) => m.metric_id),
        }))
      : fullGraph.components.map((members, i) => ({
          key: members[0]!,
          label: "Group " + (i + 1),
          members,
        }));
  const layout = useMemo(() => {
    const base = layoutAtlas(layoutGroups);
    return layoutMode === "relaxed" ? relaxAtlas(base, fullGraph) : base;
  }, [
    catalog,
    layoutMode === "component"
      ? fullGraph.components.map((c) => c.join(",")).join("|")
      : domains.join("|"),
    layoutMode,
    layoutMode === "relaxed" ? active : undefined,
  ]);
  const snapshot = useMemo(
    () =>
      makeInvestigationTopology(
        release.release_id,
        catalog,
        selected,
        active,
        hypotheses.filter((h) => active.some((w) => w.key === "local:" + h.id)),
      ),
    [release.release_id, catalog, selected, active, hypotheses],
  );
  const snapshotJson = snapshot ? JSON.stringify(snapshot) : "";
  // Keep the chosen investigation graph in the address separately from the numerical recipe.
  // Transient camera/layout coordinates and unselected draft edges are not shared.
  useEffect(() => {
    const q = new URLSearchParams(location.search);
    if (snapshotJson) q.set("graph", snapshotJson);
    else q.delete("graph");
    q.set("layers", enabled.join(","));
    if (focus) q.set("focus", focus);
    else q.delete("focus");
    if (q.toString() !== new URLSearchParams(location.search).toString())
      navigate(
        { pathname: location.pathname, search: q.toString() },
        { replace: true },
      );
  }, [
    snapshotJson,
    enabled,
    focus,
    location.search,
    location.pathname,
    navigate,
  ]);
  useEffect(() => {
    heading.current?.focus();
  }, [heading]);
  useEffect(() => {
    if (editOpen) document.getElementById("atlas-editor-title")?.focus();
  }, [editOpen]);
  useEffect(() => setListLimit(18), [query, scope, domain, nodeFilter, hops]);
  const findMatches = useMemo(
    () =>
      catalog
        .map((m) => ({
          m,
          rank: searchRank(
            query,
            m,
            content.aliases[m.metric_id] ?? [],
            names[m.metric_id],
          ),
        }))
        .filter((r) => r.rank >= 0)
        .sort(
          (a, b) =>
            b.rank - a.rank ||
            names[a.m.metric_id]!.localeCompare(names[b.m.metric_id]!),
        ),
    [catalog, query, content, names],
  );
  const searched =
    searchId && findMatches.some((r) => r.m.metric_id === searchId)
      ? searchId
      : (findMatches[0]?.m.metric_id ?? "");
  const sortedVisible = [...visibleIds].sort((a, b) =>
    names[a]!.localeCompare(names[b]!),
  );
  const listIds = query
    ? findMatches
        .map((r) => r.m.metric_id)
        .filter((id) => visibleIds.includes(id))
    : sortedVisible;
  const toggleLayer = (id: AtlasLayer) =>
    setEnabled((v) =>
      v.includes(id) ? v.filter((x) => x !== id) : [...v, id],
    );
  function chooseScope(s: Scope) {
    setScope(s);
    setExtra([]);
    setQuery("");
    if (s === "neighborhood" && !root) setRoot(focus);
    if (s === "component" && !componentAnchor)
      setComponentAnchor(focus || fullGraph.components[0]?.[0] || "");
  }
  function inspectNode(id: string) {
    setFocus(id);
    setInspection({ kind: "node", id });
    setShowMotifs(false);
  }
  function selectNode(id: string) {
    setSelected((v) =>
      v.includes(id) ? v.filter((x) => x !== id) : [...v, id],
    );
  }
  function addToView(id: string) {
    if (!byId.has(id)) return;
    setHiddenNodes((v) => v.filter((x) => x !== id));
    if (
      nodeFilter !== "all" &&
      (nodeFilter === "cleared") !== available.has(id)
    )
      setNodeFilter("all");
    setExtra((v) => stableUnique([...v, id]));
    inspectNode(id);
  }
  function expand(id: string) {
    setExtra((v) =>
      stableUnique([...v, id, ...(fullGraph.adjacency.get(id) ?? [])]),
    );
  }
  function hideWitness(key: string) {
    setHiddenWitnesses((v) => stableUnique([...v, key]));
    setNotice("Connection hidden in this canvas. The registry is unchanged.");
  }
  function resetVisibility() {
    setHiddenNodes([]);
    setHiddenWitnesses([]);
    setExtra([]);
    setNodeFilter("all");
    setNotice("Individual visibility overrides cleared.");
  }
  function openHypothesis(h?: DraftHypothesis) {
    setForm(
      h
        ? { ...h }
        : {
            id: "",
            from: focus || allIds[0] || "",
            to: "",
            label: "",
            directed: false,
          },
    );
    setEditOpen(true);
  }
  function saveHypothesis(e: React.FormEvent) {
    e.preventDefault();
    const id =
      form.id ||
      "h" + (Math.max(0, ...hypotheses.map((h) => Number(h.id.slice(1)))) + 1);
    const result = hypothesisSchema.safeParse({ ...form, id });
    if (!result.success || !byId.has(form.from) || !byId.has(form.to)) {
      setNotice(
        "Choose two different catalog indicators and enter a label up to 120 characters.",
      );
      return;
    }
    if (!form.id && hypotheses.length >= 48) {
      setNotice("This local graph supports up to 48 hypothesis links.");
      return;
    }
    const h = result.data;
    setHypotheses((v) =>
      v.some((p) => p.id === h.id)
        ? v.map((p) => (p.id === h.id ? h : p))
        : [...v, h],
    );
    setSelected((v) => stableUnique([...v, h.from, h.to]));
    setEnabled((v) =>
      v.includes("hypothesis_local") ? v : [...v, "hypothesis_local"],
    );
    setHiddenWitnesses((v) => v.filter((k) => k !== "local:" + h.id));
    setHiddenNodes((v) => v.filter((id) => id !== h.from && id !== h.to));
    setExtra((v) => stableUnique([...v, h.from, h.to]));
    setInspection({ kind: "witness", id: "local:" + h.id });
    setEditOpen(false);
    setNotice("Hypothesis saved in your graph — not a reviewed relationship.");
    requestAnimationFrame(() =>
      document
        .getElementById("atlas-inspector")
        ?.scrollIntoView({ block: "nearest" }),
    );
  }
  function removeHypothesis(id: string) {
    setHypotheses((v) => v.filter((h) => h.id !== id));
    setInspection(undefined);
    setNotice("Your hypothesis removed.");
  }
  function graphSearch(includeFocus = true) {
    const q = new URLSearchParams();
    const carriedView = new URLSearchParams(location.search).get("view");
    if (context) q.set("view", JSON.stringify(context));
    else if (carriedView) q.set("view", carriedView);
    if (snapshotJson) q.set("graph", snapshotJson);
    q.set("layers", enabled.join(","));
    if (includeFocus && focus) q.set("focus", focus);
    return q;
  }
  function continueToComposition() {
    if (!snapshot) return;
    const q = graphSearch(false);
    q.delete("layers");
    navigate({ pathname: "/explore", search: q.toString() });
  }
  const profile = (id: string) => {
    const q = graphSearch();
    q.set("from", "atlas");
    q.set("focus", id);
    return {
      pathname:
        "/indicators/" + release.release_id + "/" + encodeURIComponent(id),
      search: q.toString(),
    };
  };
  const nativeCount = snapshot?.witnesses.length ?? 0;
  const inspected =
    inspection?.kind === "node" ? byId.get(inspection.id) : undefined;
  const inspectedWitness =
    inspection?.kind === "witness"
      ? allWitnesses.find((w) => w.key === inspection.id)
      : undefined;
  const inspectedPair =
    inspection?.kind === "pair"
      ? fullGraph.pairs.get(pairKey(inspection.a, inspection.b))
      : undefined;
  const nodeWitnesses = inspected
    ? allWitnesses.filter((w) => w.members.includes(inspected.metric_id))
    : [];
  const triangleList =
    inspected && showMotifs
      ? trianglesAt(visibleGraph, inspected.metric_id)
      : [];
  const witnessDetails = (w: Witness) => (
    <div className="atlas-witness-details" key={w.key}>
      <div className="atlas-witness-head">
        <span
          className="atlas-witness-dot"
          style={{ background: witnessColor(w) }}
        />
        <strong>
          {w.type === "local"
            ? "Your unreviewed hypothesis"
            : w.type === "relation"
              ? kindNames[w.relation.kind]
              : layerList.find((l) => l.id === w.layer)?.label}
        </strong>
      </div>
      {w.type === "relation" ? (
        <RelationCard
          relation={w.relation}
          catalog={catalog}
          content={content}
          topology={topology}
          search={location.search}
          linkForParticipant={profile}
        />
      ) : (
        <>
          <h3>{w.label}</h3>
          <p className="subtle">
            {w.type === "local"
              ? "Your proposed link; not a platform claim, correlation, causal result or calculation."
              : layerList.find((l) => l.id === w.layer)?.description}
          </p>
          {w.type === "local" && w.hypothesis.directed && (
            <p>
              Proposed direction: {names[w.hypothesis.from]} →{" "}
              {names[w.hypothesis.to]}
            </p>
          )}
          <ul className="atlas-witness-members">
            {w.members.map((id) => (
              <li key={id}>
                <button onClick={() => addToView(id)}>{names[id]}</button>
                <small>{availability(byId.get(id)!)}</small>
              </li>
            ))}
          </ul>
          {w.type === "group" && (
            <a
              target="_blank"
              rel="noreferrer"
              href={
                sourceRoot +
                release.release_id +
                "/INT-01/" +
                groupSources[w.layer]
              }
            >
              Membership source ↗
            </a>
          )}
        </>
      )}
      <div className="atlas-inline-actions">
        {w.type === "local" && (
          <>
            <button onClick={() => openHypothesis(w.hypothesis)}>
              Edit hypothesis
            </button>
            <button onClick={() => removeHypothesis(w.hypothesis.id)}>
              Delete hypothesis
            </button>
          </>
        )}
        {hiddenWitnesses.includes(w.key) ? (
          <button
            onClick={() =>
              setHiddenWitnesses((v) => v.filter((k) => k !== w.key))
            }
          >
            Restore connection
          </button>
        ) : (
          <button onClick={() => hideWitness(w.key)}>
            Hide {w.type === "group" ? "membership group" : "connection"}
          </button>
        )}
        <button
          onClick={() => setExtra((v) => stableUnique([...v, ...w.members]))}
        >
          Show all participants
        </button>
      </div>
    </div>
  );
  return (
    <div className="atlas-page">
      <nav className="atlas-breadcrumb">
        <Link
          to={{
            pathname: "/indicators/" + release.release_id + "/topology",
            search: graphSearch().toString(),
          }}
        >
          ← Topology summary
        </Link>
        <span>Evidence {release.release_id}</span>
        {context && (
          <Link
            to={{ pathname: "/explore", search: graphSearch(false).toString() }}
          >
            Return to comparison
          </Link>
        )}
      </nav>
      <header className="atlas-heading">
        <div>
          <h1 ref={heading} tabIndex={-1}>
            Economic atlas
          </h1>
          <p>
            Explore how indicators are connected. Build your own investigative
            graph without choosing dates or calculations.
          </p>
        </div>
        <button className="atlas-primary" onClick={() => openHypothesis()}>
          + Add hypothesis
        </button>
      </header>
      <section className="atlas-workbench" aria-label="Graph workbench">
        <button
          className="atlas-mobile-controls"
          aria-expanded={mobileControls}
          aria-controls="atlas-controls"
          onClick={() => setMobileControls((v) => !v)}
        >
          {mobileControls ? "Hide graph controls" : "Graph controls"} ·{" "}
          {enabled.length} active layers
        </button>
        <div
          id="atlas-controls"
          className={
            "atlas-tools " + (mobileControls ? "" : "atlas-mobile-collapsed")
          }
        >
          <div className="atlas-tools-row">
            <label>
              View
              <select
                value={scope}
                onChange={(e) => chooseScope(e.target.value as Scope)}
              >
                <option value="all">Entire dictionary</option>
                <option value="domain">One domain</option>
                <option value="component">Connected component</option>
                <option value="neighborhood">Focused neighborhood</option>
                <option value="selected">Selected indicators</option>
                <option value="path" disabled={!pathRequested}>
                  Path
                </option>
                <option value="motif" disabled={!motif.length}>
                  Triangle
                </option>
              </select>
            </label>
            <label>
              Layout
              <select
                value={layoutMode}
                onChange={(e) => setLayoutMode(e.target.value)}
              >
                <option value="domain">Domain groups</option>
                <option value="component">Connected components</option>
                <option value="relaxed">Connectivity (relaxed)</option>
              </select>
            </label>
            <label>
              Connections
              <select
                value={grouped ? "grouped" : "pairs"}
                onChange={(e) => setGrouped(e.target.value === "grouped")}
              >
                <option value="grouped">Group-aware</option>
                <option value="pairs">All projected edges</option>
              </select>
            </label>
            <label>
              Indicators
              <select
                value={nodeFilter}
                onChange={(e) => setNodeFilter(e.target.value)}
              >
                <option value="all">All availability</option>
                <option value="cleared">Cleared data</option>
                <option value="metadata">Metadata only</option>
              </select>
            </label>
          </div>
          <div className="atlas-tools-row atlas-scope-controls">
            {scope === "domain" && (
              <label>
                Domain
                <select
                  value={domain}
                  onChange={(e) => {
                    setDomain(e.target.value);
                    setExtra([]);
                  }}
                >
                  {domains.map((d) => (
                    <option key={d}>{d}</option>
                  ))}
                </select>
              </label>
            )}
            {scope === "component" && (
              <label>
                Component
                <select
                  value={component[0] ?? ""}
                  onChange={(e) => {
                    setComponentAnchor(e.target.value);
                    setExtra([]);
                  }}
                >
                  {fullGraph.components.map((c, i) => (
                    <option key={c[0]} value={c[0]}>
                      Group {i + 1} · {c.length} indicator
                      {c.length === 1 ? "" : "s"}
                      {c.length === 1 ? " · " + names[c[0]!] : ""}
                    </option>
                  ))}
                </select>
              </label>
            )}
            {scope === "neighborhood" && (
              <>
                <label>
                  Focus
                  <select
                    value={root}
                    onChange={(e) => {
                      setRoot(e.target.value);
                      inspectNode(e.target.value);
                      setExtra([]);
                    }}
                  >
                    <option value="">Choose indicator</option>
                    {catalog.map((m) => (
                      <option key={m.metric_id} value={m.metric_id}>
                        {names[m.metric_id]}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Depth
                  <select
                    value={hops}
                    onChange={(e) => setHops(Number(e.target.value))}
                  >
                    {[1, 2, 3].map((n) => (
                      <option key={n} value={n}>
                        {n} hop{n === 1 ? "" : "s"}
                      </option>
                    ))}
                  </select>
                </label>
              </>
            )}
            <label className="atlas-search-label">
              Find an indicator
              <input
                type="search"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setSearchId("");
                }}
                placeholder="Try hourly pay, groceries, housing…"
              />
            </label>
            <label className="atlas-search-result">
              Match
              <select
                value={searched}
                onChange={(e) => setSearchId(e.target.value)}
              >
                {!findMatches.length && (
                  <option value="">No matching indicators</option>
                )}
                {findMatches.map(({ m }) => (
                  <option key={m.metric_id} value={m.metric_id}>
                    {names[m.metric_id]} · {availability(m)}
                  </option>
                ))}
              </select>
            </label>
            <button disabled={!searched} onClick={() => addToView(searched)}>
              Add to view
            </button>
          </div>
          <div className="atlas-layer-row" aria-label="Connection layers">
            {layerList.map((l) => (
              <label
                key={l.id}
                className={
                  enabled.includes(l.id) ? "atlas-layer active" : "atlas-layer"
                }
                title={l.description}
              >
                <input
                  type="checkbox"
                  checked={enabled.includes(l.id)}
                  onChange={() => toggleLayer(l.id)}
                />
                {l.label}
              </label>
            ))}
            <button
              onClick={() => {
                setEnabled(layerList.map((l) => l.id));
                setCuratedKinds([...relationKinds]);
              }}
            >
              All layers
            </button>
            <button onClick={() => setEnabled([])}>No layers</button>
          </div>
          <div className="atlas-mini-legend" aria-label="Graph legend">
            <span>
              <i style={{ background: "#287e70" }} />
              Data available
            </span>
            <span>
              <i style={{ background: "#c1ccca" }} />
              Metadata only
            </span>
            <span>
              <b style={{ borderColor: "#167b72" }} />
              Definition
            </span>
            <span>
              <b style={{ borderColor: "#326bb0" }} />
              Comparison
            </span>
            <span>
              <b style={{ borderColor: "#ad762f", borderStyle: "dashed" }} />
              Candidate
            </span>
            <span>
              <b style={{ borderColor: "#aa4b92", borderStyle: "dashed" }} />
              Your hypothesis
            </span>
            <span>
              <b style={{ borderColor: "#8793a8", borderStyle: "dashed" }} />
              Membership
            </span>
          </div>
          <details className="atlas-filter-details">
            <summary>
              Curated edge types · legend and individual visibility
            </summary>
            <div className="atlas-layer-row">
              {relationKinds.map((k) => (
                <label key={k}>
                  <input
                    type="checkbox"
                    checked={curatedKinds.includes(k)}
                    onChange={() =>
                      setCuratedKinds((v) =>
                        v.includes(k) ? v.filter((x) => x !== k) : [...v, k],
                      )
                    }
                  />
                  {kindNames[k]}
                </label>
              ))}
            </div>
            <p>
              Teal: cleared data or definition edges; gray nodes: metadata only.
              Blue edges: descriptive comparisons. Amber: context candidates.
              Purple dashed: your hypotheses. Diamonds in grouped mode represent
              shared groups or joint definitions. Positions, line lengths and
              path lengths are not economic strength, correlation or causality.
            </p>
            <p>
              {hiddenNodes.length} individually hidden indicators ·{" "}
              {hiddenWitnesses.length} hidden connections/groups.{" "}
              <button onClick={resetVisibility}>Restore hidden items</button>
            </p>
          </details>
        </div>
        <div className="atlas-count-row" aria-live="polite">
          <strong>
            {visibleIds.length} / {catalog.length} indicators
          </strong>
          <span>{visibleGraph.pairs.size} unique pairs</span>
          <span>{visibleGraph.components.length} connected groups</span>
          <span>
            {visibleGraph.components.filter((c) => c.length === 1).length}{" "}
            isolated
          </span>
          <span>
            {active.filter((w) => w.type === "local").length} active user
            hypotheses
          </span>
          <small>Working projection · not an empirical network</small>
        </div>
        <div className="atlas-body">
          <div className="atlas-main-area">
            <AtlasCanvas
              layout={layout}
              layoutKey={
                layoutMode +
                ":" +
                canvasVersion +
                ":" +
                (layoutMode === "component"
                  ? fullGraph.components.map((c) => c.join(",")).join("|")
                  : layoutMode === "relaxed"
                    ? active.map((w) => w.key).join("|")
                    : "stable")
              }
              fitKey={
                scope +
                ":" +
                domain +
                ":" +
                componentAnchor +
                ":" +
                root +
                ":" +
                hops +
                ":" +
                (scope === "all" ? "" : visibleIds.join(","))
              }
              ids={visibleIds}
              names={names}
              available={available}
              witnesses={active}
              graph={visibleGraph}
              grouped={grouped}
              focus={focus}
              selected={selected}
              path={path ?? []}
              domainLayout={layoutMode === "domain"}
              inspectNode={inspectNode}
              selectNode={selectNode}
              inspectWitness={(id) => setInspection({ kind: "witness", id })}
              inspectPair={(a, b) => setInspection({ kind: "pair", a, b })}
              onReset={() => setCanvasVersion((v) => v + 1)}
            />
            <button
              className="atlas-mobile-inspect"
              onClick={() =>
                document
                  .getElementById("atlas-inspector")
                  ?.scrollIntoView({ block: "start" })
              }
            >
              Inspect connection / selection ↓
            </button>
            <div className="atlas-path-tool">
              <h2>Find a connection</h2>
              <p className="subtle">
                One shortest path in the enabled catalog projection, including
                any active hypotheses. Traversal is not evidence of an economic
                effect.
              </p>
              <div className="atlas-tools-row">
                <label>
                  From
                  <select
                    value={pathFrom}
                    onChange={(e) => {
                      setPathFrom(e.target.value);
                      setPathRequested(false);
                    }}
                  >
                    <option value="">Choose start</option>
                    {catalog.map((m) => (
                      <option value={m.metric_id} key={m.metric_id}>
                        {names[m.metric_id]}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  To
                  <select
                    value={pathTo}
                    onChange={(e) => {
                      setPathTo(e.target.value);
                      setPathRequested(false);
                    }}
                  >
                    <option value="">Choose destination</option>
                    {catalog.map((m) => (
                      <option value={m.metric_id} key={m.metric_id}>
                        {names[m.metric_id]}
                      </option>
                    ))}
                  </select>
                </label>
                <button
                  disabled={!pathFrom || !pathTo || pathFrom === pathTo}
                  onClick={() => {
                    setPathRequested(true);
                    chooseScope("path");
                    setHiddenNodes((v) =>
                      v.filter((id) => id !== pathFrom && id !== pathTo),
                    );
                    setNodeFilter("all");
                  }}
                >
                  Find path
                </button>
              </div>
              {pathRequested &&
                (path ? (
                  <div className="atlas-path-results">
                    <strong>
                      {path.length - 1} hop{path.length === 2 ? "" : "s"} ·
                      select a step to inspect its witness
                    </strong>
                    {path.slice(1).map((id, i) => {
                      const a = path[i]!,
                        p = fullGraph.pairs.get(pairKey(a, id))!;
                      return (
                        <button
                          key={p.key}
                          onClick={() =>
                            setInspection({ kind: "pair", a, b: id })
                          }
                        >
                          {names[a]} — {names[id]}{" "}
                          <small>
                            {p.witnesses.map((w) => w.label).join(" · ")}
                          </small>
                        </button>
                      );
                    })}
                    <button
                      onClick={() =>
                        setSelected((v) => stableUnique([...v, ...path]))
                      }
                    >
                      Select path indicators
                    </button>
                  </div>
                ) : (
                  <p role="status">
                    No path under the active connections. You can still select
                    both indicators.
                  </p>
                ))}
            </div>
            <details className="atlas-accessible-list">
              <summary>
                Indicator list · keyboard and mobile alternative (
                {listIds.length})
              </summary>
              <div className="atlas-inline-actions">
                <button
                  disabled={!visibleIds.length}
                  onClick={() =>
                    setSelected((v) => stableUnique([...v, ...visibleIds]))
                  }
                >
                  Select visible indicators
                </button>
                <button
                  onClick={() => {
                    setQuery("");
                    setListLimit(18);
                  }}
                >
                  Clear search
                </button>
              </div>
              <ul>
                {listIds.slice(0, listLimit).map((id) => (
                  <li key={id}>
                    <button onClick={() => inspectNode(id)}>{names[id]}</button>
                    <span>
                      {availability(byId.get(id)!)} ·{" "}
                      {visibleGraph.adjacency.get(id)?.size ?? 0} neighbors
                    </span>
                    <button
                      aria-pressed={selected.includes(id)}
                      onClick={() => selectNode(id)}
                    >
                      {selected.includes(id)
                        ? "Remove from selection"
                        : "Select indicator"}
                    </button>
                  </li>
                ))}
              </ul>
              {listIds.length > listLimit && (
                <button onClick={() => setListLimit((v) => v + 36)}>
                  Show more indicators
                </button>
              )}
            </details>
          </div>
          <aside className="atlas-side" aria-label="Graph inspector">
            <section className="atlas-inspector" id="atlas-inspector">
              <h2>Inspect</h2>
              {inspected ? (
                <>
                  <h3>{names[inspected.metric_id]}</h3>
                  <p className="subtle">
                    {inspected.domain} · {availability(inspected)} ·{" "}
                    {fullGraph.adjacency.get(inspected.metric_id)?.size ?? 0}{" "}
                    active neighbors
                  </p>
                  <div className="atlas-inline-actions">
                    <button
                      className="atlas-primary"
                      aria-pressed={selected.includes(inspected.metric_id)}
                      onClick={() => selectNode(inspected.metric_id)}
                    >
                      {selected.includes(inspected.metric_id)
                        ? "Remove from selection"
                        : "Select indicator"}
                    </button>
                    <button
                      onClick={() => {
                        chooseScope("neighborhood");
                        setRoot(inspected.metric_id);
                        setHops(1);
                      }}
                    >
                      Focus neighborhood
                    </button>
                    <button onClick={() => expand(inspected.metric_id)}>
                      Expand neighbors
                    </button>
                    <button
                      onClick={() =>
                        setHiddenNodes((v) =>
                          stableUnique([...v, inspected.metric_id]),
                        )
                      }
                    >
                      Hide indicator
                    </button>
                    <button
                      onClick={() => {
                        setPathFrom(inspected.metric_id);
                        setPathRequested(false);
                      }}
                    >
                      Use as path start
                    </button>
                  </div>
                  <Link to={profile(inspected.metric_id)}>
                    Read indicator profile →
                  </Link>
                  <h4>Connections and memberships ({nodeWitnesses.length})</h4>
                  {!nodeWitnesses.length && (
                    <p>
                      No recorded connections. This does not establish
                      independence.
                    </p>
                  )}
                  <div className="atlas-inspector-links">
                    {nodeWitnesses.map((w) => (
                      <button
                        key={w.key}
                        onClick={() =>
                          setInspection({ kind: "witness", id: w.key })
                        }
                      >
                        <span
                          className="atlas-witness-dot"
                          style={{ background: witnessColor(w) }}
                        />
                        {w.label}
                        <small>
                          {w.members.length} participants ·{" "}
                          {active.includes(w)
                            ? "visible layer"
                            : "hidden or disabled"}
                        </small>
                      </button>
                    ))}
                  </div>
                  <button onClick={() => setShowMotifs((v) => !v)}>
                    {showMotifs
                      ? "Hide triangle motifs"
                      : "Inspect triangle motifs"}
                  </button>
                  {showMotifs && (
                    <div className="atlas-motifs">
                      <p>
                        {triangleList.length} triangles involving this indicator
                        in the visible projection. Shared groups can create
                        triangles; these are not empirical correlations.
                      </p>
                      {triangleList.slice(0, 12).map((t) => (
                        <button
                          key={t.join("|")}
                          onClick={() => {
                            setMotif(t);
                            chooseScope("motif");
                          }}
                        >
                          {t.map((id) => names[id]).join(" · ")}
                        </button>
                      ))}
                      {triangleList.length > 12 && (
                        <small>
                          Showing the first 12, not ranked by strength.
                        </small>
                      )}
                    </div>
                  )}
                </>
              ) : inspectedWitness ? (
                <>
                  {witnessDetails(inspectedWitness)}
                  <button
                    onClick={() => inspectNode(inspectedWitness.members[0]!)}
                  >
                    Inspect first participant
                  </button>
                </>
              ) : inspection?.kind === "pair" ? (
                <>
                  <h3>
                    {names[inspection.a]} — {names[inspection.b]}
                  </h3>
                  <p>
                    {inspectedPair?.witnesses.length ?? 0} active relationship
                    witnesses
                  </p>
                  {inspectedPair?.witnesses.map((w) => witnessDetails(w))}
                  {!inspectedPair && (
                    <p>
                      No active connection. Its underlying records may be hidden
                      or disabled.
                    </p>
                  )}
                  <div className="atlas-inline-actions">
                    <button onClick={() => inspectNode(inspection.a)}>
                      Inspect {names[inspection.a]}
                    </button>
                    <button onClick={() => inspectNode(inspection.b)}>
                      Inspect {names[inspection.b]}
                    </button>
                  </div>
                </>
              ) : (
                <p>
                  Click any indicator, group diamond or line to inspect its
                  context. You can also add an indicator from search.
                </p>
              )}
            </section>
            <section
              className="atlas-selection"
              aria-label="Investigation selection"
            >
              <h2>Investigation selection</h2>
              <p>
                <strong>{selected.length}</strong> indicators ·{" "}
                {selected.filter((id) => available.has(id)).length} with data
              </p>
              <div className="atlas-inline-actions">
                <button
                  disabled={!visibleIds.length}
                  onClick={() =>
                    setSelected((v) => stableUnique([...v, ...visibleIds]))
                  }
                >
                  Select visible
                </button>
                <button
                  disabled={!selected.length}
                  onClick={() => setSelected([])}
                >
                  Clear selection
                </button>
                {context && (
                  <button
                    onClick={() =>
                      setSelected((v) =>
                        stableUnique([
                          ...v,
                          ...context.selections.map((s) => s.metric_id),
                        ]),
                      )
                    }
                  >
                    Include current comparison
                  </button>
                )}
              </div>
              {!selected.length ? (
                <p className="subtle">
                  Select any indicators, connected or disconnected. Dates and
                  operations come later.
                </p>
              ) : (
                <ul>
                  {selected.map((id) => (
                    <li key={id}>
                      <button onClick={() => addToView(id)}>{names[id]}</button>
                      <small>{availability(byId.get(id)!)}</small>
                      <button
                        aria-label={
                          "Remove " + names[id] + " from graph selection"
                        }
                        onClick={() => selectNode(id)}
                      >
                        ×
                      </button>
                    </li>
                  ))}
                </ul>
              )}
              {!!selected.length && (
                <p className="subtle">
                  {nativeCount} active registry connections/groups and{" "}
                  {snapshot?.hypotheses.length ?? 0} user hypotheses inside
                  selection. Joint definitions transfer only with all
                  participants. No temporal selection.
                </p>
              )}
              <button
                className="atlas-primary atlas-continue"
                disabled={!selected.length}
                onClick={continueToComposition}
              >
                Continue to composition →
              </button>
              <small>
                Selected graph is carried in the link; no data or calculations
                are added automatically.
              </small>
            </section>
          </aside>
        </div>
      </section>
      {editOpen && (
        <section
          className="atlas-editor"
          aria-label="Edit unreviewed hypothesis"
        >
          <h2 id="atlas-editor-title" tabIndex={-1}>
            {form.id ? "Edit hypothesis" : "Add your own hypothesis"}
          </h2>
          <p>
            Propose a link between catalog indicators. It is local to your
            graph, always unreviewed, and its label appears in the graph link.
            Do not include private information.
          </p>
          <form onSubmit={saveHypothesis}>
            <div className="atlas-tools-row">
              <label>
                From indicator
                <select
                  value={form.from}
                  onChange={(e) =>
                    setForm((v) => ({ ...v, from: e.target.value }))
                  }
                >
                  <option value="">Choose start</option>
                  {catalog.map((m) => (
                    <option key={m.metric_id} value={m.metric_id}>
                      {names[m.metric_id]}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                To indicator
                <select
                  value={form.to}
                  onChange={(e) =>
                    setForm((v) => ({ ...v, to: e.target.value }))
                  }
                >
                  <option value="">Choose destination</option>
                  {catalog.map((m) => (
                    <option key={m.metric_id} value={m.metric_id}>
                      {names[m.metric_id]}
                    </option>
                  ))}
                </select>
              </label>
            </div>
            <label>
              Hypothesis label
              <input
                value={form.label}
                onChange={(e) =>
                  setForm((v) => ({ ...v, label: e.target.value }))
                }
                maxLength={120}
                required
                placeholder="What would you like to investigate?"
              />
            </label>
            <label className="atlas-directed">
              <input
                type="checkbox"
                checked={form.directed}
                onChange={(e) =>
                  setForm((v) => ({ ...v, directed: e.target.checked }))
                }
              />
              Show proposed direction (not verified)
            </label>
            <div className="atlas-inline-actions">
              <button className="atlas-primary" type="submit">
                Save hypothesis and select endpoints
              </button>
              <button type="button" onClick={() => setEditOpen(false)}>
                Cancel
              </button>
            </div>
          </form>
        </section>
      )}
      {notice && (
        <p className="atlas-notice" role="status">
          {notice}
        </p>
      )}
      <p className="atlas-disclaimer">
        The atlas uses the release-qualified{" "}
        <Link
          to={{
            pathname: "/indicators/" + release.release_id + "/topology",
            search: graphSearch().toString(),
          }}
        >
          catalog topology
        </Link>
        . Structural groups and curated relationships remain distinct; a missing
        edge is unknown, and user hypotheses never modify the accepted evidence
        registry.
      </p>
    </div>
  );
}
