import { useEffect, useRef, useState } from "react";
import embed, { type Result } from "vega-embed";
import type { TopLevelSpec } from "vega-lite";
import type { SelectionResult } from "../domain/contracts";
import { periodLabel, shortPeriod } from "../components/evidence";

export default function EvidenceChart({
  rows,
  selectedField,
  label,
  unit,
}: {
  rows: SelectionResult[];
  selectedField: string | null;
  label: string;
  unit: string;
}) {
  const target = useRef<HTMLDivElement>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const el = target.current;
    if (!el) return;
    let dead = false;
    let view: Result | undefined;
    setFailed(false);
    const values = rows
      .filter((r) => r.value !== null)
      .map((r) => ({
        slot: shortPeriod(r),
        year: r.selection.year,
        value: r.value,
        actual: periodLabel(r.period),
        anchor: r.anchor_period ? periodLabel(r.anchor_period) : "—",
        selected: r.field_id === selectedField,
        status: r.observation_status,
      }));
    const spec: TopLevelSpec = {
      description: label + " by selected observation period, " + unit,
      data: { values },
      width: "container",
      height: 210,
      autosize: { type: "fit", contains: "padding" },
      padding: { left: 4, right: 4, top: 8, bottom: 4 },
      mark: { type: "bar", cornerRadiusTopLeft: 3, cornerRadiusTopRight: 3 },
      encoding: {
        x: {
          field: "slot",
          type: "ordinal",
          sort: { field: "year", order: "ascending" },
          axis: { title: null, labelAngle: 0, labelOverlap: "greedy" },
        },
        y: {
          field: "value",
          type: "quantitative",
          scale: { zero: true },
          axis: { title: unit, tickCount: 4, format: "~s" },
        },
        color: {
          condition: { test: "datum.selected", value: "#126b62" },
          value: "#b9c8c4",
        },
        tooltip: [
          { field: "actual", title: "Observation period", type: "nominal" },
          { field: "anchor", title: "Anchor period", type: "nominal" },
          { field: "value", title: unit, type: "quantitative", format: ",.2f" },
          { field: "status", title: "Status", type: "nominal" },
        ],
      },
      config: {
        background: "transparent",
        view: { stroke: null },
        axis: {
          gridColor: "#e4e9e5",
          labelColor: "#364942",
          titleColor: "#364942",
          domainColor: "#b9c8c4",
          tickColor: "#b9c8c4",
          labelFont: "system-ui",
          titleFont: "system-ui",
        },
      },
    };
    // Isolate each embed so an older async render cannot modify a newer chart.
    const mount = document.createElement("div");
    el.replaceChildren(mount);
    void embed(mount, spec, { actions: false, renderer: "svg", tooltip: true })
      .then((r) => {
        if (dead) r.finalize();
        else view = r;
      })
      .catch(() => {
        if (!dead) setFailed(true);
      });
    return () => {
      dead = true;
      view?.finalize();
      mount.remove();
    };
  }, [rows, selectedField, label, unit]);
  return (
    <>
      <div
        ref={target}
        className="chart"
        role="img"
        aria-label={
          label + " chart. Exact values and dates are in the evidence table."
        }
      />
      {failed && (
        <p role="status">
          The chart could not render. The evidence table remains available.
        </p>
      )}
    </>
  );
}
