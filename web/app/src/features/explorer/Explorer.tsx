import { useEffect, useMemo, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import type { EvidenceProvider } from "../../data/port";
import type {
  Content,
  Measure,
  Release,
  Selection,
  Source,
} from "../../domain/contracts";
import { decodeRecipe, encodeRecipe, makeRecipe } from "../../domain/recipe";
import { DiscoveryPanel } from "./DiscoveryPanel";
import { InvestigationPanel, type Detail } from "./InvestigationPanel";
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
  const [detail, setDetail] = useState<Detail>();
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
  const selection = recipe?.selections[0];
  const multi = (recipe?.selections.length ?? 0) > 1;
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
    if (!recipe || !selection || multi) {
      setDetail(undefined);
      setLoading(false);
      return;
    }
    let active = true;
    setLoading(true);
    setError("");
    void (async () => {
      const ref = {
        release_id: recipe.release_id,
        metric_id: selection.metric_id,
      };
      const [measure, options, resolved] = await Promise.all([
        provider.getMeasure(ref),
        provider.getCapabilities(ref),
        provider.resolveInvestigation(recipe),
      ]);
      const result = resolved.results[0]!;
      const relevant =
        selection.operation === "level"
          ? options.levels
          : selection.operation === "frozen_percent_change" &&
              "anchor_year" in selection
            ? options.changes.filter(
                (s) =>
                  "anchor_year" in s && s.anchor_year === selection.anchor_year,
              )
            : [];
      const history = relevant.length
        ? (
            await provider.resolveInvestigation({
              ...recipe,
              alignment: "native",
              selections: relevant,
            })
          ).results
        : [];
      const ids = [
        ...new Set([result, ...history].flatMap((r) => r.source_ids)),
      ];
      const sources = (
        await Promise.all(
          ids.map((id) => provider.getSource(recipe.release_id, id)),
        )
      ).filter((s): s is Source => !!s);
      if (active) setDetail({ measure, result, history, sources, options });
    })()
      .catch((e) => {
        if (active) {
          setDetail(undefined);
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
  }, [provider, recipe, multi, selection]);
  useEffect(() => {
    if (detail && !loading && focusNew.current) {
      focusNew.current = false;
      detailRef.current?.focus();
    }
  }, [detail, loading]);
  function change(s: Selection) {
    if (!startup) return;
    navigate({
      pathname: "/explore",
      search: "?" + encodeRecipe(makeRecipe(startup.release.release_id, s)),
    });
  }
  async function open(m: Measure) {
    if (!startup) return;
    const request = ++openRequest.current;
    let options;
    try {
      options = await provider.getCapabilities({
        release_id: startup.release.release_id,
        metric_id: m.metric_id,
      });
    } catch {
      if (request === openRequest.current)
        setError("Could not load indicator capabilities.");
      return;
    }
    if (request !== openRequest.current) return;
    focusNew.current = true;
    const latest = options.levels.at(-1);
    const slot = m.slots.at(-1);
    if (latest) change(latest);
    else if (slot)
      change({
        metric_id: m.metric_id,
        definition_version: 1,
        year: slot.year,
        operation: "level",
      });
    else
      change({
        metric_id: m.metric_id,
        definition_version: 1,
        year: Number(startup.release.cutoff.slice(0, 4)),
        operation: "level",
      });
  }
  async function share() {
    try {
      await navigator.clipboard.writeText(window.location.href);
      setCopied(
        "Link copied. It preserves this evidence vintage and selection.",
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
        {multi && (
          <div className="alert" role="alert">
            This link contains multiple selections. This increment displays one
            measure at a time.{" "}
            <button onClick={() => navigate("/")}>Start a new view</button>
          </div>
        )}
        {startup && (
          <>
            <section aria-label="Start with a question" className="questions">
              {startup.content.entry_points.map((item) => (
                <button
                  key={item.metric_id}
                  className={
                    selection?.metric_id === item.metric_id
                      ? "question selected"
                      : "question"
                  }
                  onClick={() => {
                    const m = startup.catalog.find(
                      (m) => m.metric_id === item.metric_id,
                    );
                    if (m) void open(m);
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
            <div
              className={
                selection && !multi
                  ? "workspace-grid has-selection"
                  : "workspace-grid"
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
                selectedId={selection?.metric_id}
                onOpen={(m) => void open(m)}
              />
              <section
                ref={detailRef}
                tabIndex={-1}
                className="detail"
                aria-label="Investigation"
                aria-busy={loading}
              >
                {!selection && !parsed.error && (
                  <div className="empty">
                    <h2>Choose a question or indicator</h2>
                    <p>
                      Explore a measure's actual observation periods and
                      sources. Data availability differs across topics and
                      vintages.
                    </p>
                  </div>
                )}
                {selection && !multi && loading && (
                  <p role="status" className="loading">
                    Loading investigation…
                  </p>
                )}
                {detail && selection && !multi && !parsed.error && (
                  <InvestigationPanel
                    detail={detail}
                    release={startup.release}
                    copied={copied}
                    loading={loading}
                    anchorNotes={startup.content.anchor_notes}
                    onFindAnother={() =>
                      document.getElementById("search")?.focus()
                    }
                    onShare={() => void share()}
                    onChange={change}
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
