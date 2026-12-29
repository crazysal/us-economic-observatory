import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import {
  Link,
  useLocation,
  useNavigate,
  useNavigationType,
  useSearchParams,
} from "react-router-dom";
import { AtlasWorkbench, atlasLink } from "../atlas/AtlasWorkbench";
import { AppHeader } from "../../components/AppHeader";
import { formatValue, periodLabel } from "../../components/evidence";
import { SourcePanel } from "../../components/SourcePanel";
import type { EvidenceProvider } from "../../data/port";
import type {
  Content,
  IndicatorProfile,
  IndicatorTopology,
  InvestigationRecipe,
  Measure,
  Release,
  SelectionCapabilities,
  SelectionResult,
  Source,
} from "../../domain/contracts";
import { defaultLayers, layers } from "../../domain/topology";
import { compose } from "../../domain/composition";
import { selectionKey } from "../../domain/contracts";
import { reasons } from "../../domain/dispositions";
import { decodeRecipe, encodeRecipe, makeRecipe } from "../../domain/recipe";

import {
  TopologyExplorer,
  RelationshipPanel,
  topologyLink,
} from "./TopologyExplorer";

type Library = {
  release: Release;
  content: Content;
  catalog: Measure[];
  topology?: IndicatorTopology;
};
type Detail = {
  measure: Measure;
  capabilities: SelectionCapabilities;
  latest?: SelectionResult;
  sources: Source[];
};
const statusLabel = {
  allow: "Cleared",
  not_reviewed: "Not yet reviewed",
  reference_only: "Reference only",
  blocked: "Not cleared",
  unavailable: "Unavailable",
  withheld: "Withheld",
  unknown_measure: "Unknown measure",
  operator_not_enabled: "Calculation not enabled",
} as const;
const hasData = (m: Measure) => m.slots.some((s) => s.disposition === "allow");
function status(m: Measure) {
  if (hasData(m))
    return m.slots.every((s) => s.disposition === "allow")
      ? "Data available"
      : "Some periods available";
  const dispositions = [...new Set(m.slots.map((s) => s.disposition))];
  return dispositions.length === 1
    ? statusLabel[dispositions[0]!]
    : "No cleared data";
}
const profilePath = (release: string, id?: string) =>
  "/indicators/" + release + (id ? "/" + encodeURIComponent(id) : "");
const investigationPath = (
  recipe: InvestigationRecipe,
  graph?: string | null,
) => {
  const q = new URLSearchParams(encodeRecipe(recipe));
  if (graph) q.set("graph", graph);
  return { pathname: "/explore", search: q.toString() };
};
function getContext(search: string) {
  try {
    return decodeRecipe(search);
  } catch {
    return null;
  }
}

export function Indicators({ provider }: { provider: EvidenceProvider }) {
  const location = useLocation(),
    navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const navigationType = useNavigationType();
  // Router replace updates may commit after the next input event. Build rapid
  // changes on the last requested URL, not the previous render's parameters.
  // A user navigation (including Back/Forward) always supersedes this draft.
  const pendingFilters = useRef<{
    pathname: string;
    params: URLSearchParams;
  } | null>(null);
  useLayoutEffect(() => {
    const pending = pendingFilters.current;
    if (
      navigationType !== "REPLACE" ||
      pending?.pathname !== location.pathname ||
      pending.params.toString() === params.toString()
    )
      pendingFilters.current = null;
  }, [location, navigationType, params]);
  function currentFilters() {
    const pending = pendingFilters.current;
    return new URLSearchParams(
      pending?.pathname === location.pathname ? pending.params : params,
    );
  }
  function replaceFilters(next: URLSearchParams) {
    pendingFilters.current = { pathname: location.pathname, params: next };
    setParams(next, { replace: true });
  }
  const parts = location.pathname.split("/").filter(Boolean);
  const requested = parts[1];
  const topologyMode = parts[2] === "topology";
  const atlasMode = parts[2] === "atlas";
  const metric = topologyMode || atlasMode ? undefined : parts[2];
  const invalidPath = parts.length > 3;
  const [library, setLibrary] = useState<Library>();
  const [detail, setDetail] = useState<Detail>();
  const [error, setError] = useState("");
  const [searchResult, setSearchResult] = useState<{
    key: string;
    rows: Measure[];
    error: boolean;
  }>();

  const [checkedContext, setCheckedContext] = useState<{
    key: string;
    recipe?: InvestigationRecipe;
  }>();
  const [notice, setNotice] = useState("");
  const heading = useRef<HTMLHeadingElement>(null);
  const resultsHeading = useRef<HTMLHeadingElement>(null);
  const focusResults = useRef(false);
  const limit = 24;
  const [visible, setVisible] = useState(limit);
  const viewParam = params.get("view");
  const contextKey = library?.release.release_id + ":" + viewParam;
  const context =
    checkedContext?.key === contextKey ? checkedContext.recipe : undefined;
  const query = params.get("q") ?? "";
  const topic = params.get("topic") ?? "";
  const domain = params.get("domain") ?? "";
  const availability = params.get("availability") ?? "";
  const kind = params.get("kind") ?? "";
  const population = params.get("population") ?? "";
  const geography = params.get("geography") ?? "";
  const searchKey = JSON.stringify([
    library?.release.release_id,
    query,
    topic,
    domain,
    availability,
    kind,
    population,
    geography,
  ]);
  const searching = searchResult?.key !== searchKey;
  const matches = searching ? [] : searchResult.rows;
  const searchError = !searching && searchResult.error;
  const filtering = !!(
    query ||
    topic ||
    domain ||
    availability ||
    kind ||
    population ||
    geography
  );

  useEffect(() => {
    let active = true;
    setLibrary(undefined);
    setDetail(undefined);
    setError("");
    void (async () => {
      const releases = await provider.listReleases();
      const release = requested
        ? releases.find((r) => r.release_id === requested)
        : releases.at(-1);
      if (!release || invalidPath)
        throw new Error(
          "This indicator address or evidence release is not available.",
        );
      const [content, catalog, topology] = await Promise.all([
        provider.getContent(release.release_id),
        provider.searchMeasures({ release_id: release.release_id }),
        provider.getIndicatorTopology(release.release_id),
      ]);
      if (active) setLibrary({ release, content, catalog, topology });
    })().catch((e) => {
      if (active)
        setError(e instanceof Error ? e.message : "Unable to load indicators.");
    });
    return () => {
      active = false;
    };
  }, [provider, requested, invalidPath]);

  useEffect(() => {
    let active = true;
    setDetail(undefined);
    setNotice("");
    if (!metric || !library) return;
    void (async () => {
      const ref = { release_id: library.release.release_id, metric_id: metric };
      const measure = await provider.getMeasure(ref);
      if (!measure)
        throw new Error(
          "This indicator is not in the selected evidence release.",
        );
      const capabilities = await provider.getCapabilities(ref);
      const selected = [...capabilities.levels].sort(
        (a, b) => b.year - a.year,
      )[0];
      const latest = selected
        ? (
            await provider.resolveInvestigation(
              makeRecipe(ref.release_id, selected),
            )
          ).results[0]
        : undefined;
      const sources =
        latest?.disposition === "allow"
          ? (
              await Promise.all(
                latest.source_ids.map((id) =>
                  provider.getSource(ref.release_id, id),
                ),
              )
            ).filter((s): s is Source => !!s)
          : [];
      if (active) setDetail({ measure, capabilities, latest, sources });
    })().catch((e) => {
      if (active)
        setError(e instanceof Error ? e.message : "Unable to load profile.");
    });
    return () => {
      active = false;
    };
  }, [provider, library, metric]);

  useEffect(() => {
    setError("");
    // Search controls do not reset focus; moving between index/profile does.
  }, [location.pathname]);
  useEffect(() => {
    if ((library && (!metric || detail?.measure.metric_id === metric)) || error)
      heading.current?.focus();
  }, [location.pathname, library, detail, metric, error]);

  useEffect(() => {
    let active = true;
    if (!library || !viewParam) return;
    const candidate = getContext(
      new URLSearchParams({ view: viewParam }).toString(),
    );
    if (
      !candidate ||
      candidate.release_id !== library.release.release_id ||
      candidate.selections.some(
        (s) => !library.catalog.some((m) => m.metric_id === s.metric_id),
      )
    ) {
      setCheckedContext({ key: contextKey });
      return;
    }
    void provider
      .resolveInvestigation(candidate)
      .then(() => {
        if (active) setCheckedContext({ key: contextKey, recipe: candidate });
      })
      .catch(() => {
        if (active) setCheckedContext({ key: contextKey });
      });
    return () => {
      active = false;
    };
  }, [provider, library, viewParam, contextKey]);

  useEffect(() => {
    let active = true;
    setVisible(limit);
    if (!library || metric || topologyMode || atlasMode) return;
    void provider
      .searchMeasures({
        release_id: library.release.release_id,
        text: query,
        domain,
        availableOnly: availability === "available",
      })
      .then((rows) => {
        if (!active) return;
        setSearchResult({ key: searchKey, rows, error: false });
      })
      .catch(() => {
        if (active) {
          setSearchResult({ key: searchKey, rows: [], error: true });
        }
      });
    return () => {
      active = false;
    };
  }, [
    provider,
    library,
    metric,
    topologyMode,
    atlasMode,
    query,
    domain,
    availability,
    topic,
    kind,
    population,
    geography,
    searchKey,
  ]);

  useEffect(() => {
    if (focusResults.current && !searching && topic) {
      focusResults.current = false;
      resultsHeading.current?.focus();
    }
  }, [searching, topic]);
  const guide = library?.content.indicator_guide;
  const profiles = guide?.profiles ?? {};
  const catalog = library?.catalog ?? [];
  const group = guide?.groups.find((g) => g.id === topic);
  const domains = [
    ...new Set(
      (group
        ? catalog.filter((m) => group.domains.includes(m.domain))
        : catalog
      ).map((m) => m.domain),
    ),
  ].sort();
  const results = useMemo(
    () =>
      matches.filter(
        (m) =>
          (!topic || !!group?.domains.includes(m.domain)) &&
          (availability !== "unavailable" || !hasData(m)) &&
          (!kind || profiles[m.metric_id]?.kind === kind) &&
          (!population || profiles[m.metric_id]?.population === population) &&
          (!geography || m.definition?.geography === geography),
      ),
    [
      matches,
      group,
      topic,
      availability,
      kind,
      population,
      geography,
      profiles,
    ],
  );
  const shown = filtering || !guide ? results : results.filter(hasData);
  const backToIndex = library
    ? {
        pathname: profilePath(library.release.release_id),
        search: location.search,
      }
    : "/indicators";
  function setFilter(key: string, value: string) {
    const next = currentFilters();
    if (value) next.set(key, value);
    else next.delete(key);
    if (key === "topic") next.delete("domain");
    replaceFilters(next);
  }
  function clearFilters() {
    const next = new URLSearchParams();
    const view = currentFilters().get("view");
    if (view) next.set("view", view);
    replaceFilters(next);
    document.getElementById("indicator-search")?.focus();
  }
  function explore(add: boolean) {
    if (!library || !detail?.latest || detail.latest.disposition !== "allow")
      return;
    try {
      const current = add ? context : null;
      if (add && !current) return;
      const used = new Set(current?.selections.map(selectionKey));
      const latest = add
        ? [...detail.capabilities.levels]
            .sort((a, b) => b.year - a.year)
            .find((s) => !used.has(selectionKey(s)))
        : detail.latest.selection;
      if (!latest)
        throw new Error(
          "All cleared levels for this indicator are already in your comparison.",
        );
      navigate(
        investigationPath(
          compose(current ?? null, library.release.release_id, latest),
          params.get("graph"),
        ),
      );
    } catch (e) {
      setNotice(e instanceof Error ? e.message : "Unable to add indicator.");
    }
  }

  return (
    <>
      <a
        href="#indicator-main"
        className="skip"
        onClick={(e) => {
          e.preventDefault();
          document.getElementById("indicator-main")?.focus();
        }}
      >
        Skip to indicators
      </a>
      <AppHeader
        release={library?.release}
        indicators
        context={context}
        graph={params.get("graph") ?? undefined}
      />
      <main
        id="indicator-main"
        className={
          "indicator-main" + (atlasMode ? " indicator-atlas-main" : "")
        }
        tabIndex={-1}
      >
        {error ? (
          <section className="indicator-empty" role="alert">
            <h1 ref={heading} tabIndex={-1}>
              Indicator unavailable
            </h1>
            <p>{error}</p>
            <Link to="/indicators">Browse indicators</Link>
          </section>
        ) : !library || (metric && detail?.measure.metric_id !== metric) ? (
          <p role="status">Loading indicators…</p>
        ) : atlasMode ? (
          library.topology ? (
            <AtlasWorkbench
              key={library.release.release_id}
              topology={library.topology}
              catalog={catalog}
              content={library.content}
              release={library.release}
              context={context}
              heading={heading}
            />
          ) : (
            <section className="indicator-empty">
              <h1>Atlas unavailable for this release</h1>
              <Link to={backToIndex}>Browse indicators</Link>
            </section>
          )
        ) : topologyMode ? (
          library.topology ? (
            <>
              {context && (
                <div className="comparison-context">
                  <span>
                    Current comparison · {context.selections.length} selections
                  </span>
                  <Link to={investigationPath(context, params.get("graph"))}>
                    Return to comparison
                  </Link>
                </div>
              )}
              <TopologyExplorer
                topology={library.topology}
                catalog={catalog}
                content={library.content}
                search={location.search}
                heading={heading}
                setLayerParam={(value) => {
                  const next = currentFilters();
                  next.set("layers", value);
                  replaceFilters(next);
                }}
                toggleLayer={(kind) => {
                  const next = currentFilters();
                  const raw = next.get("layers");
                  const enabled = raw === null ? defaultLayers : raw.split(",");
                  next.set(
                    "layers",
                    layers
                      .filter((l) =>
                        l.id === kind
                          ? !enabled.includes(kind)
                          : enabled.includes(l.id),
                      )
                      .map((l) => l.id)
                      .join(","),
                  );
                  replaceFilters(next);
                }}
                setFocusParam={(value) => setFilter("focus", value)}
              />
            </>
          ) : (
            <section className="indicator-empty">
              <h1>Topology unavailable for this release</h1>
              <Link to={backToIndex}>Browse indicators</Link>
            </section>
          )
        ) : metric && detail ? (
          <>
            <div className="indicator-crumbs">
              <Link to={backToIndex}>← All indicators</Link>
              {library.topology && (
                <Link
                  to={atlasLink(
                    library.release.release_id,
                    location.search,
                    metric,
                  )}
                >
                  {params.get("from") === "atlas"
                    ? "Return to economic atlas"
                    : "Open in economic atlas"}
                </Link>
              )}
              {library.topology && (
                <Link
                  to={topologyLink(
                    library.release.release_id,
                    location.search,
                    metric,
                  )}
                >
                  {params.get("from") === "topology"
                    ? "Return to catalog topology"
                    : "Explore indicator connections"}
                </Link>
              )}
            </div>
            {context && (
              <div className="comparison-context">
                <span>
                  Current comparison · {context.selections.length} selections
                </span>
                <Link to={investigationPath(context, params.get("graph"))}>
                  Return to comparison
                </Link>
              </div>
            )}
            <Profile
              detail={detail}
              profile={profiles[metric]}
              release={library.release}
              heading={heading}
              onExplore={() => explore(false)}
              onAdd={context ? () => explore(true) : undefined}
              addDisabled={
                !!context &&
                (context.selections.length >= 24 ||
                  detail.capabilities.levels.every((s) =>
                    context.selections.some(
                      (c) => selectionKey(c) === selectionKey(s),
                    ),
                  ))
              }
              notice={notice}
            />
            {library.topology && (
              <RelationshipPanel
                topology={library.topology}
                catalog={catalog}
                content={library.content}
                search={location.search}
                metric={metric}
              />
            )}
          </>
        ) : (
          <>
            <section className="indicator-intro">
              <div>
                <p className="eyebrow">Indicator library</p>
                <h1 ref={heading} tabIndex={-1}>
                  Get to know the economy.
                </h1>
                <p>
                  Find a measure, understand what it means, then decide whether
                  it belongs in your investigation.
                </p>
              </div>
              <div className="indicator-count">
                <strong>
                  {catalog.filter(hasData).length} of {catalog.length}
                </strong>
                <span>indicators with cleared data</span>
                <small>Other measures have catalog metadata only.</small>
              </div>
            </section>
            {context && (
              <div className="comparison-context">
                <span>
                  Current comparison · {context.selections.length} selections
                </span>
                <Link to={investigationPath(context, params.get("graph"))}>
                  Return to comparison
                </Link>
              </div>
            )}
            {viewParam && checkedContext?.key === contextKey && !context && (
              <p className="subtle">
                No valid comparison context is available. You can still browse
                independently.
              </p>
            )}
            {library.topology && (
              <section className="topology-entry">
                <div>
                  <h2>Explore how indicators connect</h2>
                  <p>
                    See the entire dictionary, inspect its connected groups, and
                    discover why measures might belong together.
                  </p>
                </div>
                <Link
                  className="topology-action"
                  to={topologyLink(library.release.release_id, location.search)}
                >
                  Explore catalog topology →
                </Link>
                <Link
                  className="topology-action"
                  to={atlasLink(library.release.release_id, location.search)}
                >
                  Open economic atlas →
                </Link>
              </section>
            )}
            <section className="indicator-search" aria-label="Find indicators">
              <label htmlFor="indicator-search">
                Search in everyday language
              </label>
              <input
                id="indicator-search"
                type="search"
                placeholder="Try cost of living, groceries, hourly pay, house prices…"
                value={query}
                onChange={(e) => setFilter("q", e.target.value)}
              />
              <div className="indicator-filters">
                {guide && filtering && (
                  <label>
                    Topic
                    <select
                      value={topic}
                      onChange={(e) => setFilter("topic", e.target.value)}
                    >
                      <option value="">All topics</option>
                      {guide.groups.map((g) => (
                        <option key={g.id} value={g.id}>
                          {g.label}
                        </option>
                      ))}
                    </select>
                  </label>
                )}
                <label>
                  Domain
                  <select
                    value={domain}
                    onChange={(e) => setFilter("domain", e.target.value)}
                  >
                    <option value="">All domains</option>
                    {domains.map((d) => (
                      <option key={d}>{d}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Data availability
                  <select
                    value={availability}
                    onChange={(e) => setFilter("availability", e.target.value)}
                  >
                    <option value="">All indicators</option>
                    <option value="available">Cleared data</option>
                    <option value="unavailable">No cleared data</option>
                  </select>
                </label>
                {filtering && (
                  <button
                    type="button"
                    className="share"
                    onClick={clearFilters}
                  >
                    Clear filters
                  </button>
                )}
              </div>
              <details className="indicator-more-filters">
                <summary>More filters (where definitions are cleared)</summary>
                <div className="indicator-filters">
                  <label>
                    Measure kind
                    <select
                      value={kind}
                      onChange={(e) => setFilter("kind", e.target.value)}
                    >
                      <option value="">Any kind</option>
                      {[...new Set(Object.values(profiles).map((p) => p.kind))]
                        .sort()
                        .map((k) => (
                          <option key={k}>{k}</option>
                        ))}
                    </select>
                  </label>
                  <label>
                    Population
                    <select
                      value={population}
                      onChange={(e) => setFilter("population", e.target.value)}
                    >
                      <option value="">Any population</option>
                      {[
                        ...new Set(
                          Object.values(profiles).map((p) => p.population),
                        ),
                      ]
                        .sort()
                        .map((p) => (
                          <option key={p}>{p}</option>
                        ))}
                    </select>
                  </label>
                  <label>
                    Geography
                    <select
                      value={geography}
                      onChange={(e) => setFilter("geography", e.target.value)}
                    >
                      <option value="">Any geography</option>
                      {[
                        ...new Set(
                          catalog.flatMap((m) =>
                            m.definition ? [m.definition.geography] : [],
                          ),
                        ),
                      ]
                        .sort()
                        .map((g) => (
                          <option key={g}>{g}</option>
                        ))}
                    </select>
                  </label>
                </div>
              </details>
            </section>
            {guide && !filtering && (
              <section
                aria-label="Browse by topic"
                className="indicator-topics"
              >
                <div className="indicator-section-heading">
                  <h2>Browse by topic</h2>
                </div>
                <div className="topic-grid">
                  {guide.groups.map((g) => {
                    const members = catalog.filter((m) =>
                      g.domains.includes(m.domain),
                    );
                    return (
                      <button
                        key={g.id}
                        className="topic-card"
                        onClick={() => {
                          focusResults.current = true;
                          setFilter("topic", g.id);
                        }}
                      >
                        <strong>{g.label}</strong>
                        <span>{g.description}</span>
                        <small>
                          {members.length} indicators ·{" "}
                          {members.filter(hasData).length} with data
                        </small>
                      </button>
                    );
                  })}
                </div>
              </section>
            )}
            <section
              className="indicator-results"
              aria-label="Indicator results"
              aria-busy={searching}
            >
              <div className="indicator-section-heading">
                <h2 ref={resultsHeading} tabIndex={-1}>
                  {filtering || !guide
                    ? "Matching indicators"
                    : "Explore indicators with cleared data"}
                </h2>
                <span role="status">
                  {searching
                    ? "Searching…"
                    : searchError
                      ? "Search unavailable"
                      : shown.length + " indicators"}
                </span>
              </div>
              {!searching && !searchError && !shown.length && (
                <div className="indicator-empty">
                  <p>No indicators match these filters.</p>
                  <button className="share" onClick={clearFilters}>
                    Clear filters
                  </button>
                </div>
              )}
              {searchError && (
                <p role="alert">
                  Search could not be loaded. Try changing a filter.
                </p>
              )}
              {!searching && (
                <ul className="indicator-list">
                  {shown.slice(0, visible).map((m) => (
                    <li key={m.metric_id}>
                      <Link
                        to={{
                          pathname: profilePath(
                            library.release.release_id,
                            m.metric_id,
                          ),
                          search: location.search,
                        }}
                      >
                        <span className="indicator-list-copy">
                          <strong>
                            {profiles[m.metric_id]?.title ?? m.label}
                          </strong>
                          {profiles[m.metric_id] && <small>{m.label}</small>}
                          <small>
                            {m.domain}
                            {profiles[m.metric_id]
                              ? " · " + profiles[m.metric_id]!.kind
                              : ""}
                          </small>
                        </span>
                        <span
                          className={
                            "indicator-status " + (hasData(m) ? "has-data" : "")
                          }
                        >
                          {status(m)}
                        </span>
                        <span aria-hidden="true">→</span>
                      </Link>
                    </li>
                  ))}
                </ul>
              )}
              {shown.length > visible && !searching && (
                <button
                  className="share"
                  onClick={() => setVisible((v) => v + limit)}
                >
                  Show more ({shown.length - visible} remaining)
                </button>
              )}
              {!filtering && guide && (
                <button
                  className="share"
                  onClick={() => setFilter("availability", "unavailable")}
                >
                  Browse indicators without cleared data
                </button>
              )}
            </section>
          </>
        )}
      </main>
      <footer>
        <span>
          US Economic Observatory ·{" "}
          {library?.release.release_id ?? "Indicator library"}
        </span>
        <a
          href="https://github.com/crazysal/us-economic-observatory"
          target="_blank"
          rel="noreferrer"
        >
          Research repository
        </a>
      </footer>
    </>
  );
}

function Profile({
  detail,
  profile,
  release,
  heading,
  onExplore,
  onAdd,
  addDisabled,
  notice,
}: {
  detail: Detail;
  profile?: IndicatorProfile;
  release: Release;
  heading: React.RefObject<HTMLHeadingElement | null>;
  onExplore: () => void;
  onAdd?: () => void;
  addDisabled: boolean;
  notice: string;
}) {
  const { measure: m, latest, capabilities, sources } = detail;
  const available =
    latest?.disposition === "allow" && latest.value !== null && !!m.definition;
  const def = available ? m.definition : null;
  return (
    <article className="indicator-profile">
      <section className="profile-hero">
        <div>
          <p className="eyebrow">
            {m.domain}
            {profile ? " · " + profile.kind : ""}
          </p>
          <h1 ref={heading} tabIndex={-1}>
            {profile?.title ?? m.label}
          </h1>
          {profile && <p className="canonical-label">{m.label}</p>}
          <p className="profile-meaning">
            {profile?.meaning ??
              (def
                ? def.scope
                : "This measure is listed in the integrated research catalog. Its detailed definition and values are not cleared for this release.")}
          </p>
          <span className={"indicator-status " + (available ? "has-data" : "")}>
            {status(m)}
          </span>
        </div>
        <aside className="profile-observation">
          {available && latest && latest.value !== null ? (
            <>
              <p className="eyebrow">Latest cleared observation</p>
              <strong className="profile-value">
                {formatValue(latest.value, latest.unit)}
              </strong>
              <span>{latest.unit}</span>
              <p>
                {periodLabel(latest.period)} · {latest.observation_status}
              </p>
              <button className="primary" onClick={onExplore}>
                Explore data
              </button>
              {onAdd && (
                <button
                  className="share"
                  disabled={addDisabled}
                  onClick={onAdd}
                >
                  Add to current comparison
                </button>
              )}
              {onAdd && addDisabled && (
                <small>
                  No additional cleared level can be added (duplicate or
                  selection limit).
                </small>
              )}
            </>
          ) : (
            <>
              <h2>No cleared numeric data</h2>
              <p>
                Explore the catalog metadata below. A withheld or missing value
                is not zero.
              </p>
            </>
          )}
        </aside>
      </section>
      {notice && (
        <p role="status" className="notice">
          {notice}
        </p>
      )}
      {profile && def && (
        <div className="profile-explainer">
          <section>
            <h2>Why it matters</h2>
            <p>{profile.why}</p>
          </section>
          <section>
            <h2>How to read it</h2>
            <p>{profile.reading}</p>
          </section>
          <section className="profile-limit">
            <h2>What it cannot tell you</h2>
            <p>{profile.limits}</p>
          </section>
        </div>
      )}
      <section className="profile-coverage">
        <h2>What data can I use?</h2>
        <p>
          {capabilities.levels.length} cleared observations ·{" "}
          {capabilities.changes.length} reviewed percent-change{" "}
          {capabilities.changes.length === 1 ? "window" : "windows"}. Evidence
          cutoff {release.cutoff.slice(0, 10)} (Pacific).
        </p>
        <ul
          className="coverage-grid"
          aria-label="Observation availability by year"
        >
          {m.slots.map((slot) => (
            <li
              key={slot.year}
              className={slot.disposition === "allow" ? "cleared" : ""}
            >
              <strong>{slot.year}</strong>
              <span>{statusLabel[slot.disposition]}</span>
              {slot.period && <small>{periodLabel(slot.period)}</small>}
            </li>
          ))}
        </ul>
        {m.slots.some((s) => s.disposition !== "allow") && (
          <ul className="coverage-reasons">
            {[...new Set(m.slots.map((s) => s.disposition))]
              .filter((d) => d !== "allow")
              .map((d) => (
                <li key={d}>
                  <strong>{statusLabel[d]}:</strong> {reasons[d]}
                </li>
              ))}
          </ul>
        )}
        {capabilities.levels.length > 0 && (
          <p className="subtle">
            Only exact reviewed observations and comparison windows are
            available in the explorer. This is not continuous series coverage.
          </p>
        )}
      </section>
      <section className="profile-metadata">
        <h2>Measure details</h2>
        <dl>
          <div>
            <dt>Catalog identifier</dt>
            <dd>
              {m.metric_id} · definition v{m.definition_version}
            </dd>
          </div>
          <div>
            <dt>Evidence release</dt>
            <dd>{release.release_id}</dd>
          </div>
          <div>
            <dt>Catalog period basis</dt>
            <dd>{m.period_basis}</dd>
          </div>
          {def && (
            <>
              <div>
                <dt>Geography</dt>
                <dd>{def.geography}</dd>
              </div>
              {profile && (
                <div>
                  <dt>Population / coverage</dt>
                  <dd>{profile.population}</dd>
                </div>
              )}
              <div>
                <dt>Frequency</dt>
                <dd>{def.frequency}</dd>
              </div>
              <div>
                <dt>Unit</dt>
                <dd>{def.unit}</dd>
              </div>
              <div>
                <dt>Price basis</dt>
                <dd>{def.price_basis}</dd>
              </div>
              <div>
                <dt>Seasonal adjustment</dt>
                <dd>{def.seasonal_adjustment}</dd>
              </div>
            </>
          )}
        </dl>
        {def && latest && (
          <SourcePanel definition={def} sources={sources} result={latest} />
        )}
      </section>
    </article>
  );
}
