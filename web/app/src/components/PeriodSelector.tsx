import { useId } from "react";
import type {
  Measure,
  Selection,
  SelectionCapabilities,
} from "../domain/contracts";
import { slotLabel } from "./evidence";

export function PeriodSelector({
  metric,
  current,
  options,
  onChange,
  anchorNotes,
  disabled = false,
  compact = false,
}: {
  metric: Measure;
  current: Selection;
  options: SelectionCapabilities;
  onChange: (s: Selection) => void;
  anchorNotes: Record<string, string>;
  disabled?: boolean;
  compact?: boolean;
}) {
  const uid = useId();
  const anchors = options.changes.filter((s) => s.year === current.year);
  const canChange = anchors.length > 0;
  return (
    <div>
      <div className="controls">
        <div>
          <label htmlFor={uid + "-period"}>Observation period</label>
          <select
            id={uid + "-period"}
            disabled={disabled}
            value={current.year}
            onChange={(e) => {
              const year = Number(e.target.value);
              const compatible =
                "anchor_year" in current
                  ? options.changes.find(
                      (s) =>
                        s.year === year &&
                        "anchor_year" in s &&
                        s.anchor_year === current.anchor_year,
                    )
                  : undefined;
              onChange(
                compatible ?? {
                  metric_id: current.metric_id,
                  definition_version: 1,
                  year,
                  operation: "level",
                },
              );
            }}
          >
            {!metric.slots.some((s) => s.year === current.year) && (
              <option value={current.year}>{current.year} · absent</option>
            )}
            {[...metric.slots].reverse().map((s) => (
              <option key={s.year} value={s.year}>
                {slotLabel(s)}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor={uid + "-view-mode"}>View</label>
          <select
            id={uid + "-view-mode"}
            disabled={disabled}
            value={
              current.operation === "frozen_percent_change"
                ? "change"
                : current.operation === "level"
                  ? "level"
                  : "unsupported"
            }
            onChange={(e) => {
              if (e.target.value === "level")
                onChange({
                  metric_id: current.metric_id,
                  definition_version: 1,
                  year: current.year,
                  operation: "level",
                });
              else {
                const a = anchors.at(-1);
                if (a) onChange(a);
              }
            }}
          >
            <option value="level">Observed level</option>
            <option value="change" disabled={!canChange}>
              Percent change
            </option>
            {!["level", "frozen_percent_change"].includes(
              current.operation,
            ) && <option value="unsupported">Unsupported operation</option>}
          </select>
        </div>
        {current.operation === "frozen_percent_change" &&
          "anchor_year" in current && (
            <div>
              <label htmlFor={uid + "-baseline"}>Baseline period</label>
              <select
                id={uid + "-baseline"}
                disabled={disabled}
                value={current.anchor_year}
                onChange={(e) => {
                  const a = anchors.find(
                    (s) =>
                      "anchor_year" in s &&
                      s.anchor_year === Number(e.target.value),
                  );
                  if (a) onChange(a);
                }}
              >
                {!anchors.some(
                  (s) =>
                    "anchor_year" in s && s.anchor_year === current.anchor_year,
                ) && (
                  <option value={current.anchor_year}>
                    {current.anchor_year} · not cleared
                  </option>
                )}
                {anchors.map(
                  (s) =>
                    "anchor_year" in s && (
                      <option key={s.anchor_year} value={s.anchor_year}>
                        {s.anchor_year}
                        {s.anchor_year === current.year - 1
                          ? " · prior year"
                          : ""}
                      </option>
                    ),
                )}
              </select>
              {anchorNotes[String(current.anchor_year)] && (
                <small className="baseline-note">
                  {anchorNotes[String(current.anchor_year)]}
                </small>
              )}
            </div>
          )}
      </div>
      {!compact && (
        <p className="subtle">
          New indicators start at a cleared observation where available. Periods
          are selected snapshots, not necessarily annual totals. Changes use
          reviewed earlier observations only; the baseline is retained when
          supported.
        </p>
      )}
    </div>
  );
}
