import {
  resultSchema,
  recipeSchema,
  selectionKey,
  type Measure,
  type Source,
  type InvestigationResult,
} from "./contracts";

export function investigationExport(
  result: InvestigationResult,
  measures: (Measure | undefined)[],
  sources: Source[],
) {
  const recipe = recipeSchema.parse(result.recipe);
  if (
    result.release_id !== recipe.release_id ||
    result.results.length !== recipe.selections.length ||
    measures.length !== result.results.length
  )
    throw new Error("Export does not match recipe.");
  const selectedSources = new Map<string, Source>();
  const selections = result.results.map((raw, i) => {
    const r = resultSchema.parse(raw);
    const m = measures[i];
    if (
      selectionKey(r.selection) !== selectionKey(recipe.selections[i]!) ||
      (m && m.metric_id !== r.selection.metric_id)
    )
      throw new Error("Export selection mismatch.");
    if (r.disposition === "allow") {
      if (!m?.definition) throw new Error("Export definition missing.");
      for (const id of r.source_ids) {
        const source = sources.find((s) => s.id === id);
        if (!source) throw new Error("Export source missing.");
        selectedSources.set(id, source);
      }
    }
    return {
      ...r,
      label: m?.label ?? r.selection.metric_id,
      domain: m?.domain ?? null,
      definition: r.disposition === "allow" ? m!.definition : null,
    };
  });
  return {
    schema: "investigation-export/v1",
    release_id: result.release_id,
    cutoff: result.cutoff,
    recipe,
    alignment_status: result.alignment_status,
    interpretation: result.interpretation,
    selections,
    sources: [...selectedSources.values()],
  };
}
type Export = ReturnType<typeof investigationExport>;
function cell(value: unknown): string {
  if (value === null || value === undefined) return "";
  if (typeof value === "number") return String(value);
  let s = String(value);
  if (/^[\s]*[=+@-]/.test(s) || /^[\t\r\n]/.test(s)) s = "'" + s;
  return '"' + s.replaceAll('"', '""') + '"';
}
export function investigationCsv(exp: Export): string {
  const rows = exp.selections.map((r) => ({
    release_id: exp.release_id,
    cutoff: exp.cutoff,
    alignment: exp.recipe.alignment,
    alignment_status: exp.alignment_status,
    interpretation: exp.interpretation,
    metric_id: r.selection.metric_id,
    definition_version: r.selection.definition_version,
    label: r.label,
    domain: r.domain,
    requested_year: r.selection.year,
    operation: r.selection.operation,
    requested_anchor_year:
      "anchor_year" in r.selection ? r.selection.anchor_year : null,
    disposition: r.disposition,
    reason: r.reason,
    observation_status: r.observation_status,
    value: r.value,
    unit: r.unit,
    period_start: r.period?.[0],
    period_end: r.period?.[1],
    anchor_start: r.anchor_period?.[0],
    anchor_end: r.anchor_period?.[1],
    scope: r.definition?.scope,
    geography: r.definition?.geography,
    frequency: r.definition?.frequency,
    seasonal_adjustment: r.definition?.seasonal_adjustment,
    price_basis: r.definition?.price_basis,
    method_url: r.definition?.method_url,
    method_locator: r.definition?.method_locator,
    field_id: r.field_id,
    observation_refs: r.observation_refs.join("; "),
    canonical_refs: r.canonical_refs.join("; "),
    source_ids: r.source_ids.join("; "),
    sources_json: JSON.stringify(
      exp.sources.filter((s) => r.source_ids.includes(s.id)),
    ),
  }));
  return (
    [
      Object.keys(rows[0]!).map(cell).join(","),
      ...rows.map((r) => Object.values(r).map(cell).join(",")),
    ].join("\r\n") + "\r\n"
  );
}
