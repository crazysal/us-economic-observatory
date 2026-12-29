import { lazy, Suspense } from "react";
import type {
  Measure,
  Release,
  Selection,
  SelectionResult,
  Source,
} from "../../domain/contracts";
import { formatValue, periodLabel } from "../../components/evidence";
import { PeriodSelector } from "../../components/PeriodSelector";
import { EvidenceTable } from "../../components/EvidenceTable";
import { SourcePanel } from "../../components/SourcePanel";
import { reasons } from "../../domain/dispositions";
const EvidenceChart = lazy(() => import("../../visualization/EvidenceChart"));
export type Detail = {
  measure?: Measure;
  result: SelectionResult;
  history: SelectionResult[];
  sources: Source[];
  options: { levels: Selection[]; changes: Selection[] };
};
export function InvestigationPanel({
  detail,
  release,
  copied,
  onShare,
  onFindAnother,
  onChange,
  loading,
  anchorNotes,
}: {
  detail: Detail;
  release: Release;
  copied: string;
  onShare: () => void;
  onFindAnother: () => void;
  onChange: (s: Selection) => void;
  loading: boolean;
  anchorNotes: Record<string, string>;
}) {
  const current = detail.result.selection;
  const metric = detail.measure;
  return (
    <article>
      <button className="find-another" onClick={onFindAnother}>
        Find another indicator
      </button>
      <div className="detail-heading">
        <div>
          <span className="eyebrow">
            {metric?.domain ?? "Evidence"} · {release.release_id}
          </span>
          <h2>{metric?.label ?? current.metric_id}</h2>
          <p>
            {metric?.definition?.scope ??
              "This indicator is in the integrated research catalog. Numeric publication is governed separately."}
          </p>
        </div>
        <button className="share" disabled={loading} onClick={onShare}>
          Share link
        </button>
      </div>
      {copied && (
        <p role="status" className="notice">
          {copied}
        </p>
      )}
      {metric && (
        <PeriodSelector
          metric={metric}
          current={current}
          options={detail.options}
          onChange={onChange}
          anchorNotes={anchorNotes}
        />
      )}
      {detail.result.disposition !== "allow" ? (
        <div className="unavailable" role="status">
          <h3>{detail.result.disposition.replaceAll("_", " ")}</h3>
          <p>{detail.result.reason || reasons[detail.result.disposition]}</p>
          <p>Try another period or measure. Missing data are not zero.</p>
        </div>
      ) : (
        <>
          <div className="stat">
            <div>
              <span>
                {current.operation === "level"
                  ? "Selected level"
                  : "Reviewed percent change"}
              </span>
              <strong>
                {formatValue(detail.result.value!, detail.result.unit)}
              </strong>
              <span>
                {detail.result.unit === "percent" ? "" : detail.result.unit}
              </span>
            </div>
            <div className="stat-period">
              <span>Actual period</span>
              <b>{periodLabel(detail.result.period)}</b>
              {detail.result.anchor_period && (
                <>
                  <span>Compared with</span>
                  <b>{periodLabel(detail.result.anchor_period)}</b>
                </>
              )}
              <small>
                {detail.result.observation_status} · cutoff{" "}
                {release.cutoff.slice(0, 10)} (Pacific)
              </small>
            </div>
          </div>
          <figure className="figure">
            <figcaption>
              <h3>
                {metric?.label} —{" "}
                {current.operation === "level"
                  ? "reviewed selected levels"
                  : "change from " + periodLabel(detail.result.anchor_period)}
              </h3>
              <p>
                {detail.result.unit} · {metric?.definition?.geography} ·{" "}
                {detail.history.length} reviewed observations · cutoff{" "}
                {release.cutoff.slice(0, 10)} (Pacific)
              </p>
            </figcaption>
            <Suspense fallback={<p role="status">Loading chart…</p>}>
              <EvidenceChart
                rows={detail.history}
                selectedField={detail.result.field_id}
                label={metric?.label ?? current.metric_id}
                unit={detail.result.unit ?? ""}
              />
            </Suspense>
            <p className="subtle">
              Selected observation highlighted (
              {periodLabel(detail.result.period)}). Bars show all cleared
              discrete snapshots for this view, not continuous coverage.{" "}
              {detail.history.some(
                (r) => r.observation_status === "preliminary",
              ) && "Includes preliminary observations; see table for status. "}
              Source:{" "}
              {[...new Set(detail.sources.map((s) => s.publisher))].join("; ")}.
            </p>
          </figure>
          <EvidenceTable
            rows={detail.history}
            label={metric?.label ?? current.metric_id}
            unit={detail.result.unit}
            selectedField={detail.result.field_id}
            isChange={current.operation === "frozen_percent_change"}
          />
        </>
      )}
      {metric?.definition && (
        <SourcePanel
          definition={metric.definition}
          sources={detail.sources}
          result={detail.result}
        />
      )}
      <p className="interpretation">
        Exploratory evidence, not an explanation of individual outcomes or proof
        of causation.
      </p>
    </article>
  );
}
