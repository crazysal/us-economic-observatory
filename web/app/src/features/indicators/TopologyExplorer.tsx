import { useEffect, useMemo, useRef, useState, type RefObject } from "react";
import { Link, type To } from "react-router-dom";
import type {
  Content,
  IndicatorRelation,
  IndicatorTopology,
  Measure,
  TopologyLayer,
} from "../../domain/contracts";
import {
  connectionsFor,
  defaultLayers,
  layers,
  summarizeTopology,
} from "../../domain/topology";
import { searchRank } from "../../domain/indicatorSearch";

const repo =
  "https://github.com/crazysal/us-economic-observatory/blob/4cdb6d7ebd4b6c1a7848d9219132e33e363c9601/";
const labelFor = (kind: TopologyLayer) =>
  layers.find((l) => l.id === kind)!.label;
const status = (m: Measure) =>
  m.slots.some((s) => s.disposition === "allow")
    ? "Data available"
    : [...new Set(m.slots.map((s) => s.disposition))]
        .map(
          (s) =>
            ({
              not_reviewed: "Not yet reviewed",
              reference_only: "Reference only",
              blocked: "Not cleared",
              withheld: "Withheld",
              unavailable: "Unavailable",
              allow: "Cleared",
              unknown_measure: "Unknown measure",
              operator_not_enabled: "Calculation not enabled",
            })[s],
        )
        .join(" · ") || "No cleared data";
export function topologyLink(release: string, search: string, focus?: string) {
  const q = new URLSearchParams(search);
  for (const k of [...q.keys()])
    if (!["view", "layers", "graph"].includes(k)) q.delete(k);
  if (focus) q.set("focus", focus);
  return {
    pathname: "/indicators/" + release + "/topology",
    search: q.toString(),
  };
}
type Common = {
  topology: IndicatorTopology;
  catalog: Measure[];
  content: Content;
  search: string;
};
const nameFor = (content: Content, m: Measure) =>
  content.indicator_guide?.profiles[m.metric_id]?.title ?? m.label;
function profileLink(release: string, search: string, mid: string) {
  const q = new URLSearchParams(search);
  for (const k of [...q.keys()])
    if (!["view", "layers", "graph"].includes(k)) q.delete(k);
  q.set("from", "topology");
  q.set("focus", mid);
  return {
    pathname: "/indicators/" + release + "/" + encodeURIComponent(mid),
    search: q.toString(),
  };
}
export function RelationCard({
  relation: r,
  catalog,
  content,
  topology,
  search,
  linkForParticipant,
}: Common & {
  relation: IndicatorRelation;
  linkForParticipant?: (id: string) => To;
}) {
  return (
    <article className="relation-card">
      <span className="topology-tag">
        {r.review === "definition"
          ? "Definition / mechanical structure"
          : r.review === "reviewed_comparison"
            ? "Reviewed descriptive comparison"
            : "Context candidate · indeterminate relationship"}
      </span>
      <h3>{r.label}</h3>
      <ul className="topology-participants">
        {r.participants.map((p) => {
          const m = catalog.find((m) => m.metric_id === p.metric_id)!;
          return (
            <li key={p.metric_id}>
              <Link
                to={
                  linkForParticipant
                    ? linkForParticipant(p.metric_id)
                    : profileLink(topology.release_id, search, p.metric_id)
                }
              >
                {nameFor(content, m)}
              </Link>
              {p.role !== "peer" && <span> · {p.role}</span>}{" "}
              <small>{status(m)}</small>
            </li>
          );
        })}
      </ul>
      <p>{r.why}</p>
      <p className="topology-limit">{r.limits}</p>
      {r.review === "definition" && (
        <p className="subtle">
          Definition sources:{" "}
          {r.kind === "component" ? (
            <a
              href="https://www.bls.gov/news.release/archives/cpi_12102026.htm"
              target="_blank"
              rel="noreferrer"
            >
              BLS CPI table, November 2026
            </a>
          ) : (
            <a
              href={
                repo + "research/" + topology.release_id + "/INT-01/metrics.csv"
              }
              target="_blank"
              rel="noreferrer"
            >
              Integrated metric dictionary
            </a>
          )}
        </p>
      )}
      {!!r.claim_dependencies.length && (
        <details>
          <summary>Reviewed evidence windows and claim references</summary>
          {r.claim_dependencies.map((d) => (
            <div key={d.claim_id}>
              <p>
                <a
                  href={
                    repo + "publication/" + topology.release_id + "/claims.csv"
                  }
                  target="_blank"
                  rel="noreferrer"
                >
                  {d.claim_id}
                </a>
              </p>
              <ul>
                {d.selections.map((s, i) => (
                  <li key={i}>
                    {nameFor(
                      content,
                      catalog.find((m) => m.metric_id === s.metric_id)!,
                    )}{" "}
                    ·{" "}
                    {"anchor_year" in s
                      ? s.anchor_year + " → " + s.year + " change"
                      : s.year + " level"}
                  </li>
                ))}
              </ul>
            </div>
          ))}
          <p>
            These are exact reviewed selection references, not new comparisons
            or values.
          </p>
        </details>
      )}
    </article>
  );
}
export function RelationshipPanel(props: Common & { metric: string }) {
  const { topology, metric, search } = props;
  const { groups, relations } = connectionsFor(topology, metric);
  return (
    <section className="topology-panel" aria-label="Related indicators">
      <div className="topology-panel-heading">
        <div>
          <h2>Related indicators</h2>
          <p>
            See why measures might belong in the same investigation. A
            connection does not establish cause and effect.
          </p>
        </div>
        <Link
          className="topology-action"
          to={topologyLink(topology.release_id, search, metric)}
        >
          Explore this indicator in the catalog →
        </Link>
      </div>
      {relations.length ? (
        <div className="relation-grid">
          {relations.map((r) => (
            <RelationCard key={r.id} {...props} relation={r} />
          ))}
        </div>
      ) : (
        <p>
          No individually curated relationships yet. That is not evidence of
          independence.
        </p>
      )}
      <p className="subtle">
        {groups.length} structural groups across the catalog. Explore their
        membership, including indicators without cleared data.
      </p>
    </section>
  );
}
export function TopologyExplorer({
  topology,
  catalog,
  content,
  search,
  heading,
  setLayerParam,
  toggleLayer,
  setFocusParam,
}: Common & {
  heading: RefObject<HTMLHeadingElement | null>;
  setLayerParam: (value: string) => void;
  toggleLayer: (kind: TopologyLayer) => void;
  setFocusParam: (value: string) => void;
}) {
  const params = new URLSearchParams(search);
  const rawLayers = params.get("layers");
  const enabled =
    rawLayers === null
      ? defaultLayers
      : layers
          .filter((l) => rawLayers.split(",").includes(l.id))
          .map((l) => l.id);
  const enabledKey = enabled.join(",");
  const stats = useMemo(
    () => summarizeTopology(catalog, topology, enabled),
    [catalog, topology, enabledKey],
  );
  const [component, setComponent] = useState("");
  const [query, setQuery] = useState("");
  const [availability, setAvailability] = useState("all");
  const [visible, setVisible] = useState(24);
  const [allComponents, setAllComponents] = useState(false);
  const focus = params.get("focus") ?? "";
  const inspectorHeading = useRef<HTMLHeadingElement>(null);
  const pendingInspect = useRef(false);
  const selected = catalog.find((m) => m.metric_id === focus);
  const chosenComponent = stats.components.find((c) => c[0] === component);
  const details = selected
    ? connectionsFor(topology, selected.metric_id)
    : undefined;
  const focusedComponent = stats.components.findIndex((c) => c.includes(focus));
  useEffect(() => {
    setVisible(24);
  }, [query, availability, component, enabledKey]);
  useEffect(() => {
    setComponent("");
    setAllComponents(false);
  }, [enabledKey]);
  useEffect(() => {
    heading.current?.focus();
  }, [heading]);
  const matches = catalog
    .filter(
      (m) =>
        (!chosenComponent || chosenComponent.includes(m.metric_id)) &&
        (availability === "all" ||
          (availability === "cleared") ===
            m.slots.some((s) => s.disposition === "allow")) &&
        searchRank(
          query,
          m,
          content.aliases[m.metric_id] ?? [],
          content.indicator_guide?.profiles[m.metric_id]?.title,
        ) >= 0,
    )
    .sort((a, b) => nameFor(content, a).localeCompare(nameFor(content, b)));
  useEffect(() => {
    if (pendingInspect.current) {
      pendingInspect.current = false;
      inspectorHeading.current?.focus();
    }
  }, [focus]);
  const inspect = (id: string) => {
    if (id === focus) inspectorHeading.current?.focus();
    else {
      pendingInspect.current = true;
      setFocusParam(id);
    }
  };
  const groupDetails =
    details?.groups.filter((g) => enabled.includes(g.kind)) ?? [];
  const groupSources: Record<string, string> = {
    domain: "metrics.csv",
    shared_input: "metrics.csv",
    hypothesis: "hypotheses.csv",
    recorded_comparison: "relationships.csv",
    balance_sheet: "balance_sheet_catalog.csv",
  };
  return (
    <div className="topology">
      <nav className="indicator-crumbs">
        <Link
          to={{
            pathname: "/indicators/" + topology.release_id,
            search: params.has("view")
              ? new URLSearchParams({ view: params.get("view")! }).toString()
              : "",
          }}
        >
          ← All indicators
        </Link>
      </nav>
      <header className="topology-intro">
        <p className="eyebrow">Indicator library · {topology.release_id}</p>
        <h1 ref={heading} tabIndex={-1}>
          How is the economy connected?
        </h1>
        <Link
          className="topology-action"
          to={{
            pathname: "/indicators/" + topology.release_id + "/atlas",
            search,
          }}
        >
          Open economic atlas →
        </Link>
        <p>
          Explore the whole indicator dictionary, from shared research questions
          to mechanical definitions. Choose which kinds of connections count,
          then inspect clusters and individual measures.
        </p>
      </header>
      <section
        className="topology-panel topology-overview"
        aria-label="Topology summary"
      >
        <h2>
          {stats.components.length === 1
            ? "One connected catalog"
            : stats.components.length + " connected groups"}
        </h2>
        <p>
          {stats.components[0]?.length ?? 0} of {catalog.length} indicators are
          in the largest connected group. {stats.isolates} are isolated with
          these layers selected.
        </p>
        <div className="topology-stats" aria-live="polite">
          <div>
            <strong>{catalog.length}</strong>
            <span>Indicators</span>
          </div>
          <div>
            <strong>{stats.pairCount.toLocaleString("en-US")}</strong>
            <span>Unique connected pairs</span>
          </div>
          <div>
            <strong>{stats.incidences.toLocaleString("en-US")}</strong>
            <span>Layer-pair connections</span>
          </div>
          <div>
            <strong>{stats.isolates}</strong>
            <span>Isolated indicators</span>
          </div>
        </div>
        <p className="subtle">
          A connected group (component) means every member can be reached
          through a chain of selected connections. Multiple layers can connect
          the same pair. A chain is not a proven economic relationship.
        </p>
        <div className="topology-component-strip" aria-label="Component sizes">
          {stats.components.map((c, i) => (
            <span
              key={c[0]}
              style={{
                flexGrow: c.length,
                background:
                  i === 0
                    ? "#23704e"
                    : i === 1
                      ? "#648da4"
                      : i === 2
                        ? "#aa8150"
                        : "#a4ada7",
              }}
              title={c.length + " indicators"}
            />
          ))}
        </div>
        <div className="topology-component-summary">
          {stats.components.slice(0, 3).map((c, i) => (
            <span key={c[0]}>
              Group {i + 1}: <strong>{c.length}</strong>
            </span>
          ))}
          {stats.components.length > 3 && (
            <span>+ {stats.components.length - 3} other groups</span>
          )}
        </div>
      </section>
      <section className="topology-panel" aria-label="Connection layers">
        <div className="topology-panel-heading">
          <div>
            <h2>What counts as a connection?</h2>
            <p>
              Switch layers independently. All {catalog.length} indicators
              remain visible, even when no layers are selected.
            </p>
          </div>
          <div className="topology-actions">
            <button onClick={() => setLayerParam(defaultLayers.join(","))}>
              Reset default
            </button>
            <button onClick={() => setLayerParam("")}>Clear layers</button>
          </div>
        </div>
        <div className="topology-layers">
          {layers.map((l) => (
            <label
              key={l.id}
              className={
                enabled.includes(l.id)
                  ? "topology-layer chosen"
                  : "topology-layer"
              }
            >
              <input
                type="checkbox"
                checked={enabled.includes(l.id)}
                onChange={() => toggleLayer(l.id)}
              />
              <span>
                <strong>{l.label}</strong>
                <small>{l.description}</small>
              </span>
              <b>{stats.layerCounts[l.id]}</b>
            </label>
          ))}
        </div>
        <p className="subtle">
          {topology.recorded_comparison_count} research comparison records
          include {topology.within_measure_comparison_count} within-indicator
          comparisons, which do not connect distinct indicators. Groups are
          represented once; pair counts are projections of membership, not
          measurements of correlation.
        </p>
      </section>
      <section className="topology-panel" aria-label="Connected groups">
        <div className="topology-panel-heading">
          <div>
            <h2>Explore connected groups</h2>
            <p>
              Choose a group to browse its members, or look across the entire
              dictionary.
            </p>
          </div>
          <button onClick={() => setComponent("")}>All indicators</button>
        </div>
        <div className="topology-components">
          {stats.components
            .slice(0, allComponents ? stats.components.length : 6)
            .map((c, i) => {
              const domains = [
                ...new Set(
                  c.map(
                    (id) => catalog.find((m) => m.metric_id === id)!.domain,
                  ),
                ),
              ].sort();
              const n = c.filter((id) =>
                catalog
                  .find((m) => m.metric_id === id)!
                  .slots.some((s) => s.disposition === "allow"),
              ).length;
              return (
                <button
                  className={
                    component === c[0]
                      ? "topology-component chosen"
                      : "topology-component"
                  }
                  aria-pressed={component === c[0]}
                  onClick={() => setComponent(c[0]!)}
                  key={c[0]}
                >
                  <strong>
                    Group {i + 1} · {c.length} indicator
                    {c.length === 1 ? "" : "s"}
                  </strong>
                  <span>
                    {c.length === 1
                      ? nameFor(
                          content,
                          catalog.find((m) => m.metric_id === c[0])!,
                        )
                      : domains.join(" · ")}
                  </span>
                  <small>
                    {n} with cleared data{c.length === 1 ? " · isolated" : ""}
                  </small>
                </button>
              );
            })}
        </div>
        {stats.components.length > 6 && (
          <button onClick={() => setAllComponents((v) => !v)}>
            {allComponents
              ? "Show fewer groups"
              : "Show all " + stats.components.length + " groups"}
          </button>
        )}
      </section>
      <div className="topology-browser">
        <section className="topology-panel" aria-label="Dictionary members">
          <h2>Dictionary members</h2>
          <p>
            {chosenComponent
              ? "Selected group: " + chosenComponent.length + " indicators"
              : "Entire dictionary"}
          </p>
          <label className="topology-field">
            Find an indicator
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Try groceries or mortgage"
            />
          </label>
          <label className="topology-field">
            Data availability
            <select
              value={availability}
              onChange={(e) => setAvailability(e.target.value)}
            >
              <option value="all">All indicators</option>
              <option value="cleared">With cleared data</option>
              <option value="metadata">Without cleared data</option>
            </select>
          </label>
          <p role="status">{matches.length} matching indicators</p>
          <ul className="topology-members">
            {matches.slice(0, visible).map((m) => (
              <li key={m.metric_id}>
                <button
                  className={focus === m.metric_id ? "selected" : ""}
                  aria-pressed={focus === m.metric_id}
                  onClick={() => inspect(m.metric_id)}
                >
                  <strong>{nameFor(content, m)}</strong>
                  <span>
                    {m.domain} · {stats.neighbors.get(m.metric_id)!.size}{" "}
                    neighbors
                  </span>
                  <small
                    className={
                      m.slots.some((s) => s.disposition === "allow")
                        ? "topology-available"
                        : ""
                    }
                  >
                    {status(m)}
                  </small>
                </button>
              </li>
            ))}
          </ul>
          {matches.length > visible && (
            <button onClick={() => setVisible((v) => v + 24)}>
              Show more indicators
            </button>
          )}
        </section>
        <section className="topology-panel" aria-label="Indicator connections">
          <h2 ref={inspectorHeading} tabIndex={-1}>
            Inspect an indicator
          </h2>
          {selected && details ? (
            <>
              <h3>{nameFor(content, selected)}</h3>
              <p>
                {selected.domain} · {status(selected)}
              </p>
              <p>
                {stats.neighbors.get(focus)!.size} neighbors · Group{" "}
                {focusedComponent + 1} (
                {stats.components[focusedComponent]!.length} indicators)
              </p>
              <Link to={profileLink(topology.release_id, search, focus)}>
                Open indicator profile →
              </Link>
              <h3 className="topology-subheading">Structural memberships</h3>
              <p>
                {groupDetails.length} groups in selected layers. Expand a
                membership to explore its other indicators.
              </p>
              {groupDetails.map((g) => (
                <details className="topology-membership" key={g.id}>
                  <summary>
                    {labelFor(g.kind)} · {g.label} ({g.members.length})
                  </summary>
                  <ul>
                    {g.members
                      .filter((m) => m.metric_id !== focus)
                      .map((ref) => {
                        const m = catalog.find(
                          (m) => m.metric_id === ref.metric_id,
                        )!;
                        return (
                          <li key={m.metric_id}>
                            <button onClick={() => inspect(m.metric_id)}>
                              {nameFor(content, m)}
                            </button>
                            <small>{status(m)}</small>
                          </li>
                        );
                      })}
                  </ul>
                  <a
                    href={
                      repo +
                      "research/" +
                      topology.release_id +
                      "/INT-01/" +
                      groupSources[g.kind]
                    }
                    target="_blank"
                    rel="noreferrer"
                  >
                    Research membership source
                  </a>
                </details>
              ))}
              {!groupDetails.length && (
                <p className="subtle">
                  No structural membership active for this indicator.
                </p>
              )}
              <h3 className="topology-subheading">Curated relationships</h3>
              <p>
                {enabled.includes("reviewed")
                  ? "Included in the current pair counts."
                  : "Shown for interpretation; not included in pair counts unless the curated layer is selected."}
              </p>
              {details.relations.map((r) => (
                <RelationCard
                  key={r.id}
                  relation={r}
                  topology={topology}
                  content={content}
                  catalog={catalog}
                  search={search}
                />
              ))}
              {!details.relations.length && (
                <p>
                  No individually curated relationship yet. An unknown
                  relationship does not mean no relationship exists.
                </p>
              )}
            </>
          ) : (
            <p>
              Select any indicator from the dictionary. You can inspect its
              connections even if it has no published values.
            </p>
          )}
        </section>
      </div>
      <section className="topology-panel topology-method">
        <h2>How to read this network</h2>
        <p>
          Data availability is separate from connectivity. The topology uses
          membership and curated definitions, not empirical correlation or
          causal discovery. Multiple memberships can overlap; no transitive
          relationship is inferred. A missing edge is simply not recorded here.
          Group distances are not confidence scores.
        </p>
        <p>
          Sources:{" "}
          <a
            href={repo + "research/" + topology.release_id + "/INT-01/"}
            target="_blank"
            rel="noreferrer"
          >
            Accepted integration ledgers
          </a>{" "}
          and{" "}
          <a
            href={repo + "publication/" + topology.release_id + "/"}
            target="_blank"
            rel="noreferrer"
          >
            publication review
          </a>
          . The topology never adds numerical evidence or modifies your
          comparison.
        </p>
      </section>
    </div>
  );
}
