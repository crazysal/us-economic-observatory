import { useEffect, useMemo, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import type { EvidenceProvider } from "../../data/port";
import type {
  Content,
  Measure,
  Release,
  Selection,
  InvestigationRecipe,
} from "../../domain/contracts";
import { decodeRecipe, encodeRecipe } from "../../domain/recipe";
import { DiscoveryPanel } from "./DiscoveryPanel";
import { compose, removeSelection, sameRecipe } from "../../domain/composition";
import { selectionKey } from "../../domain/contracts";
import { loadInvestigation, type InvestigationView } from "./loadInvestigation";
import { InvestigationWorkspace } from "./InvestigationWorkspace";
type Startup = { release: Release; content: Content; catalog: Measure[] };

export function Explorer({ provider }: { provider: EvidenceProvider }) {
  const location = useLocation(),
    navigate = useNavigate();
  const [startup, setStartup] = useState<Startup>();
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [domain, setDomain] = useState("");
  const [only, setOnly] = useState(false);
  const [matches, setMatches] = useState<Measure[]>([]);
  const [view, setView] = useState<InvestigationView>();
  const [replacement, setReplacement] = useState<number>();
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState("");
  const focusNew = useRef(false);
  const openRequest = useRef(0);
  const detailRef = useRef<HTMLElement>(null);
  const parsed = useMemo(() => {
    try {
      return { recipe: decodeRecipe(location.search), error: "" };
    } catch {
      return {
        recipe: null,
        error: "This investigation link is invalid or unsupported.",
      };
    }
  }, [location.search]);
  const recipe = parsed.recipe;
  const selections = recipe?.selections ?? [];
  const ready = !!(recipe && view && sameRecipe(view.resolved.recipe, recipe));
  const busy = loading || (!!recipe && !ready);
  const routeRef = useRef(location.search);
  routeRef.current = location.search;
  useEffect(() => {
    let active = true;
    void (async () => {
      const releases = await provider.listReleases();
      const release = recipe
        ? releases.find((r) => r.release_id === recipe.release_id)
        : releases.at(-1);
      if (!release) throw new Error("This evidence release is not installed.");
      const [content, catalog] = await Promise.all([
        provider.getContent(release.release_id),
        provider.searchMeasures({ release_id: release.release_id }),
      ]);
      if (active) {
        setStartup({ release, content, catalog });
        setError("");
      }
    })().catch((e) => {
      if (active) {
        setStartup(undefined);
        setError(e instanceof Error ? e.message : "Unable to load evidence.");
      }
    });
    return () => {
      active = false;
    };
  }, [provider, recipe?.release_id]);
  useEffect(() => {
    if (!startup) return;
    let active = true;
    void provider
      .searchMeasures({
        release_id: startup.release.release_id,
        text: query,
        domain,
        availableOnly: only,
      })
      .then((v) => {
        if (active) setMatches(v);
      })
      .catch(() => {
        if (active) setError("Discovery is unavailable.");
      });
    return () => {
      active = false;
    };
  }, [provider, startup, query, domain, only]);
  useEffect(() => {
    setCopied("");
    setReplacement(undefined);
    if (!recipe) {
      setView(undefined);
      setLoading(false);
      return;
    }
    let active = true;
    setLoading(true);
    setError("");
    void loadInvestigation(provider, recipe)
      .then((v) => {
        if (active) setView(v);
      })
      .catch((e) => {
        if (active) {
          setView(undefined);
          setError(
            e instanceof Error ? e.message : "Could not resolve investigation.",
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [provider, recipe]);

  useEffect(() => {
    if (ready && !loading && focusNew.current) {
      focusNew.current = false;
      detailRef.current?.focus();
    }
  }, [ready, loading]);

  function go(next: InvestigationRecipe | null, focus = false) {
    ++openRequest.current;
    setReplacement(undefined);
    focusNew.current = focus;
    if (next)
      navigate({ pathname: "/explore", search: "?" + encodeRecipe(next) });
    else navigate("/");
  }
  function edit(index: number, s: Selection) {
    if (!recipe || !startup || !ready) return;
    try {
      go(compose(recipe, startup.release.release_id, s, index));
    } catch (e) {
      setCopied(e instanceof Error ? e.message : "Cannot change selection.");
    }
  }
  function focusSearch(index?: number) {
    ++openRequest.current;
    setReplacement(index);
    document.getElementById("search")?.focus();
  }
  async function open(m: Measure, start = false) {
    if (!startup || (!start && recipe && !ready)) return;
    const request = ++openRequest.current;
    const route = location.search;
    const current = start ? null : recipe;
    const index = start ? undefined : replacement;
    try {
      const options = await provider.getCapabilities({
        release_id: startup.release.release_id,
        metric_id: m.metric_id,
      });
      if (request !== openRequest.current || routeRef.current !== route) return;
      const used = new Set(
        current?.selections.filter((_, i) => i !== index).map(selectionKey),
      );
      const latest = [...options.levels]
        .reverse()
        .find((s) => !used.has(selectionKey(s)));
      const other = [...options.changes]
        .reverse()
        .find((s) => !used.has(selectionKey(s)));
      const candidate: Selection = latest ??
        other ?? {
          metric_id: m.metric_id,
          definition_version: 1,
          year:
            m.slots.at(-1)?.year ?? Number(startup.release.cutoff.slice(0, 4)),
          operation: "level",
        };
      go(compose(current, startup.release.release_id, candidate, index), true);
    } catch (e) {
      if (request === openRequest.current && routeRef.current === route)
        setCopied(e instanceof Error ? e.message : "Could not add indicator.");
    }
  }
  async function share() {
    try {
      await navigator.clipboard.writeText(window.location.href);
      setCopied(
        "Link copied. It preserves this evidence vintage, order and all selections.",
      );
    } catch {
      setCopied(
        "Copy the address from your browser to share this investigation.",
      );
    }
  }
  const domains = useMemo(
    () => [...new Set(startup?.catalog.map((m) => m.domain) ?? [])].sort(),
    [startup],
  );
  const count = startup?.catalog.filter((m) => m.definition).length ?? 0;
  return (
    <>
      <a
        href="#workspace"
        className="skip"
        onClick={(e) => {
          e.preventDefault();
          document.getElementById("workspace")?.focus();
        }}
      >
        Skip to explorer
      </a>
      <header className="topbar">
        <div className="brand">
          <span className="brandmark" aria-hidden="true">
            <i />
            <i />
            <i />
          </span>
          <div>
            <strong>US Economic Observatory</strong>
            <span>Independent evidence exploration</span>
          </div>
        </div>
        <span className="vintage">
          {startup ? (
            <>
              Evidence <strong>{startup.release.release_id}</strong>
            </>
          ) : (
            "Loading evidence"
          )}
        </span>
      </header>
      <main id="workspace" tabIndex={-1}>
        <section className="hero">
          <div className="hero-copy">
            <h1>{startup?.content.heading ?? "Explore the economy"}</h1>
            <p>{startup?.content.intro}</p>
          </div>
          {startup && (
            <div className="hero-note">
              <strong>
                {count} of {startup.catalog.length}
              </strong>
              <span>indicators cleared for numeric exploration</span>
              <small>
                Other indicators are discoverable, not necessarily publishable.
              </small>
            </div>
          )}
        </section>
        {error && (
          <div className="alert" role="alert">
            {error}{" "}
            <button
              onClick={() => {
                navigate("/");
                window.location.reload();
              }}
            >
              Return to explorer
            </button>
          </div>
        )}
        {parsed.error && (
          <div className="alert" role="alert">
            {parsed.error}{" "}
            <button onClick={() => navigate("/")}>Reset view</button>
          </div>
        )}
        {startup && (
          <>
            {!recipe && (
              <section
                className="curated-section"
                aria-label="Start with an investigation"
              >
                <h2>Start with an investigation</h2>
                <div className="questions curated">
                  {startup.content.investigations.map((item) => (
                    <button
                      className="question"
                      key={item.id}
                      onClick={() => go(item.recipe, true)}
                    >
                      <strong>{item.question}</strong>
                      <span>{item.description}</span>
                      <span className="question-arrow" aria-hidden="true">
                        ↗
                      </span>
                    </button>
                  ))}
                </div>
              </section>
            )}
            {!recipe && (
              <section aria-label="Start with a question" className="questions">
                {startup.content.entry_points.map((item) => (
                  <button
                    key={item.metric_id}
                    className="question"
                    onClick={() => {
                      const m = startup.catalog.find(
                        (m) => m.metric_id === item.metric_id,
                      );
                      if (m) void open(m, true);
                    }}
                  >
                    <strong>{item.question}</strong>
                    <span>{item.description}</span>
                    <span className="question-arrow" aria-hidden="true">
                      +
                    </span>
                  </button>
                ))}
              </section>
            )}
            <div
              className={
                recipe ? "workspace-grid has-selection" : "workspace-grid"
              }
            >
              <DiscoveryPanel
                {...{
                  query,
                  setQuery,
                  domain,
                  setDomain,
                  only,
                  setOnly,
                  matches,
                  domains,
                }}
                selectedIds={selections.map((s) => s.metric_id)}
                composing={!!recipe}
                replacement={
                  replacement === undefined
                    ? undefined
                    : (view?.details[replacement]?.measure?.label ??
                      selections[replacement]?.metric_id)
                }
                onCancel={() => {
                  ++openRequest.current;
                  setReplacement(undefined);
                }}
                disabled={!!recipe && busy}
                onOpen={(m) => void open(m)}
              />
              <section
                ref={detailRef}
                tabIndex={-1}
                className="detail"
                aria-label="Investigation"
                aria-busy={!!recipe && busy}
              >
                {!recipe && !parsed.error && (
                  <div className="empty">
                    <h2>Choose a question or indicator</h2>
                    <p>
                      Explore a measure's actual observation periods and
                      sources. Data availability differs across topics and
                      vintages.
                    </p>
                  </div>
                )}
                {recipe && busy && !error && (
                  <p role="status" className="loading">
                    Updating investigation…
                  </p>
                )}
                {!recipe && copied && (
                  <p role="status" className="notice">
                    {copied}
                  </p>
                )}
                {view &&
                  recipe &&
                  view.resolved.release_id === startup.release.release_id &&
                  !parsed.error &&
                  !error && (
                    <InvestigationWorkspace
                      view={view}
                      recipe={view.resolved.recipe}
                      release={startup.release}
                      content={startup.content}
                      notice={copied}
                      loading={busy}
                      onNotice={setCopied}
                      onChange={edit}
                      onAlignment={(alignment) => go({ ...recipe, alignment })}
                      onReplace={focusSearch}
                      onAdd={() => focusSearch()}
                      onRemove={(i) => go(removeSelection(recipe, i), true)}
                      onReset={() => go(null)}
                      onShare={() => void share()}
                      onOpen={(r) => go(r, true)}
                    />
                  )}
              </section>
            </div>
          </>
        )}
        {!startup && !error && (
          <p role="status">Loading the reviewed evidence release…</p>
        )}
      </main>
      <footer>
        <span>
          US Economic Observatory ·{" "}
          {startup?.release.release_id ?? "Evidence explorer"}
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
