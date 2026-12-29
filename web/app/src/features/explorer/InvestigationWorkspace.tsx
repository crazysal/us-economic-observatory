import { formatValue, periodLabel } from "../../components/evidence";
import type {
  Content,
  InvestigationRecipe,
  Selection,
  Release,
} from "../../domain/contracts";
import { sameRecipe } from "../../domain/composition";
import { investigationCsv, investigationExport } from "../../domain/export";
import type { InvestigationView } from "./loadInvestigation";
import { InvestigationPanel } from "./InvestigationPanel";

const alignmentText = {
  native:
    "Each measure keeps its own observation and baseline periods. Units and populations may differ.",
  matched:
    "Exact dates match for all selected observations and baselines. This does not establish comparable units or populations.",
  incompatible_periods:
    "Selected observation or baseline dates differ. The measures remain visible separately; no common-period conclusion is supported.",
  incomplete:
    "At least one requested selection has no cleared value. A full comparison cannot be confirmed.",
};
const alignmentLabel = {
  native: "Native periods",
  matched: "Exact periods match",
  incompatible_periods: "Periods do not match",
  incomplete: "Incomplete evidence",
};

function download(name: string, type: string, data: string) {
  const url = URL.createObjectURL(new Blob([data], { type }));
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function InvestigationWorkspace({
  view,
  recipe,
  release,
  content,
  loading,
  notice,
  onNotice,
  onChange,
  onAlignment,
  onReplace,
  onRemove,
  onAdd,
  onReset,
  onOpen,
  onShare,
}: {
  view: InvestigationView;
  recipe: InvestigationRecipe;
  release: Release;
  content: Content;
  loading: boolean;
  notice: string;
  onNotice: (s: string) => void;
  onChange: (index: number, s: Selection) => void;
  onAlignment: (alignment: InvestigationRecipe["alignment"]) => void;
  onReplace: (index: number) => void;
  onRemove: (index: number) => void;
  onAdd: () => void;
  onReset: () => void;
  onOpen: (recipe: InvestigationRecipe) => void;
  onShare: () => void;
}) {
  const curated = content.investigations.find((c) =>
    sameRecipe(c.recipe, recipe),
  );
  const ids = new Set(recipe.selections.map((s) => s.metric_id));
  const related = content.investigations.filter((c) =>
    curated
      ? curated.related.includes(c.id)
      : c.recipe.selections.some((s) => ids.has(s.metric_id)),
  );
  const status = view.resolved.alignment_status;
  function exportFile(format: "json" | "csv") {
    if (loading || !sameRecipe(view.resolved.recipe, recipe)) return;
    try {
      const exp = investigationExport(
        view.resolved,
        view.details.map((d) => d.measure),
        view.details.flatMap((d) => d.sources),
      );
      download(
        `investigation-${release.release_id}.${format}`,
        format === "json" ? "application/json" : "text/csv;charset=utf-8",
        format === "json"
          ? JSON.stringify(exp, null, 2) + "\n"
          : investigationCsv(exp),
      );
    } catch {
      onNotice("The current evidence could not be exported safely.");
    }
  }
  return (
    <>
      <div className="investigation-header">
        <div>
          <span className="eyebrow">
            {recipe.selections.length}{" "}
            {recipe.selections.length === 1 ? "selection" : "selections"}
          </span>
          <h2>{curated?.question ?? "Your investigation"}</h2>
          {curated && <p>{curated.description}</p>}
        </div>
        <div className="workspace-actions">
          <button
            className="primary"
            disabled={loading || recipe.selections.length >= 24}
            onClick={onAdd}
          >
            + Add indicator
          </button>
          <button className="share" disabled={loading} onClick={onShare}>
            Share link
          </button>
          <button
            className="share"
            disabled={loading}
            onClick={() => exportFile("json")}
          >
            Download JSON
          </button>
          <button
            className="share"
            disabled={loading}
            onClick={() => exportFile("csv")}
          >
            Download CSV
          </button>
          <button className="share" onClick={onReset}>
            Start over
          </button>
        </div>
        {notice && (
          <p role="status" className="notice">
            {notice}
          </p>
        )}
        {recipe.selections.length > 1 && (
          <div className="alignment">
            <div>
              <label htmlFor="alignment">Compare periods</label>
              <select
                id="alignment"
                disabled={loading}
                value={recipe.alignment}
                onChange={(e) =>
                  onAlignment(
                    e.target.value as InvestigationRecipe["alignment"],
                  )
                }
              >
                <option value="native">Keep native periods</option>
                <option value="same_period">Check exact period match</option>
              </select>
            </div>
            <p aria-live="polite">
              <strong>
                {loading ? "Checking periods…" : alignmentLabel[status]}
              </strong>
              {!loading && <span>{alignmentText[status]}</span>}
            </p>
          </div>
        )}
        {recipe.selections.length > 1 && (
          <section
            className="comparison-summary"
            aria-label="Selected evidence at a glance"
          >
            <h3>At a glance</h3>
            <ul>
              {view.details.map((d, i) => {
                const r = d.result;
                return (
                  <li key={i}>
                    <span className="summary-name">
                      {d.measure?.label ?? r.selection.metric_id}
                      <small>
                        {r.selection.operation === "frozen_percent_change"
                          ? "Reviewed change"
                          : "Selected level"}
                      </small>
                    </span>
                    <span className="summary-value">
                      {r.value === null
                        ? r.disposition.replaceAll("_", " ")
                        : formatValue(r.value, r.unit)}
                      {r.value !== null && r.unit !== "percent" && (
                        <small>{r.unit}</small>
                      )}
                    </span>
                    <span className="summary-period">
                      {r.period
                        ? periodLabel(r.period)
                        : "Requested " + r.selection.year}
                      {r.anchor_period && (
                        <small>vs {periodLabel(r.anchor_period)}</small>
                      )}
                      {r.observation_status && (
                        <small>{r.observation_status}</small>
                      )}
                    </span>
                  </li>
                );
              })}
            </ul>
            <p className="subtle">
              Cutoff {release.cutoff.slice(0, 10)} (Pacific). Edit each window
              below; only reviewed changes are enabled. Baselines are retained
              where supported.
            </p>
          </section>
        )}
      </div>
      <div className="indicator-stack">
        {view.details.map((detail, i) => (
          <InvestigationPanel
            key={i + ":" + detail.result.selection.metric_id}
            detail={detail}
            release={release}
            loading={loading}
            anchorNotes={content.anchor_notes}
            index={i}
            compact={recipe.selections.length > 1}
            onChange={(s) => onChange(i, s)}
            onReplace={() => onReplace(i)}
            onRemove={() => onRemove(i)}
          />
        ))}
      </div>
      {recipe.selections.length > 1 && (
        <p className="interpretation">
          Juxtaposition is exploratory evidence, not a computed relationship or
          proof of causation.
        </p>
      )}
      {related.length > 0 && (
        <section className="related" aria-label="Related investigations">
          <h3>Try another perspective</h3>
          <p className="subtle">
            Open a separate starting investigation, with its own periods and
            measures. Your previous view remains in browser history.
          </p>
          {related.map((c) => (
            <button
              className="related-link"
              disabled={loading}
              key={c.id}
              onClick={() => onOpen(c.recipe)}
            >
              <strong>{c.question}</strong>
              <span>{c.description}</span>
            </button>
          ))}
        </section>
      )}
    </>
  );
}
