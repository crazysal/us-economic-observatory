import { z } from "zod";

const year = z.number().int().min(1).max(9999);
const id = z.string().min(1).max(150);
const releaseId = z.string().regex(/^v\d{4}\.\d{2}(?:\.\d+)?$/);
const date = z.string().regex(/^\d{4}-\d{2}-\d{2}$/);
const base = { metric_id: id, definition_version: z.literal(1), year };
const operations = [
  "level",
  "indexed_change",
  "rolling_window",
  "aggregate",
  "lead_lag",
  "association",
  "event_window",
] as const;
export const selectionSchema = z.union([
  z.strictObject({ ...base, operation: z.enum(operations) }),
  z
    .strictObject({
      ...base,
      operation: z.literal("frozen_percent_change"),
      anchor_year: year,
    })
    .refine((s) => s.anchor_year < s.year, "Anchor must precede endpoint"),
]);
export const recipeSchema = z
  .strictObject({
    schema: z.literal("investigation/v1"),
    release_id: releaseId,
    alignment: z.enum(["native", "same_period"]),
    selections: z.array(selectionSchema).min(1).max(24),
  })
  .refine(
    (r) => new Set(r.selections.map(selectionKey)).size === r.selections.length,
    "Duplicate selection",
  );

export type Selection = z.infer<typeof selectionSchema>;
export type InvestigationRecipe = z.infer<typeof recipeSchema>;
export function selectionKey(s: Selection): string {
  return [
    s.metric_id,
    s.definition_version,
    s.year,
    s.operation,
    "anchor_year" in s ? s.anchor_year : "",
  ].join(":");
}

export const dispositionSchema = z.enum([
  "allow",
  "unknown_measure",
  "unavailable",
  "not_reviewed",
  "blocked",
  "reference_only",
  "withheld",
  "operator_not_enabled",
]);
export type Disposition = z.infer<typeof dispositionSchema>;
const cutoff = z.iso.datetime({ offset: true });
const interval = z.tuple([date, date]);
const lineage = z.array(id);
const definitionSchema = z.strictObject({
  scope: z.string(),
  unit: z.string(),
  geography: z.string(),
  frequency: z.string(),
  seasonal_adjustment: z.string(),
  price_basis: z.string(),
  method_url: z.url(),
  method_locator: z.string(),
});
export const measureSchema = z.strictObject({
  metric_id: id,
  definition_version: z.literal(1),
  label: z.string(),
  domain: z.string(),
  period_basis: z.string(),
  slots: z.array(
    z.strictObject({
      year,
      disposition: dispositionSchema,
      period: interval.nullable(),
    }),
  ),
  denied_comparisons: z.array(
    z.strictObject({ year, anchor_year: year, disposition: dispositionSchema }),
  ),
  definition: definitionSchema.nullable(),
});
export const resultSchema = z
  .strictObject({
    selection: selectionSchema,
    disposition: dispositionSchema,
    reason: z.string(),
    observation_status: z.string().nullable(),
    value: z.number().finite().nullable(),
    unit: z.string().nullable(),
    period: interval.nullable(),
    anchor_period: interval.nullable(),
    field_id: id.nullable(),
    source_ids: lineage,
    observation_refs: lineage,
    canonical_refs: lineage,
  })
  .superRefine((r, ctx) => {
    const ok = r.disposition === "allow";
    const fail = (message: string) => ctx.addIssue({ code: "custom", message });
    if (
      ok &&
      (r.value === null ||
        !r.unit ||
        !r.period ||
        !r.field_id ||
        !r.observation_status ||
        !r.source_ids.length ||
        !r.observation_refs.length ||
        !r.canonical_refs.length)
    )
      fail("Allowed result incomplete");
    if (
      !ok &&
      (r.value !== null ||
        r.unit !== null ||
        r.period !== null ||
        r.anchor_period !== null ||
        r.field_id !== null ||
        r.observation_status !== null ||
        r.source_ids.length ||
        r.observation_refs.length ||
        r.canonical_refs.length)
    )
      fail("Denied result contains evidence");
    if (
      ok &&
      (r.selection.operation === "frozen_percent_change") !==
        Boolean(r.anchor_period)
    )
      fail("Anchor mismatch");
  });
const sourceSchema = z.strictObject({
  id,
  publisher: z.string(),
  series_code: z.string(),
  url: z.url(),
  locator: z.string(),
  release_date: z.string(),
  research_release_date: z.string(),
  retrieved_at_utc: z.string(),
  rights: z.string(),
  rights_url: z.url(),
  research_url: z.url(),
  historical_access: z.string(),
});
const guideSchema = z.strictObject({
  release_id: releaseId,
  groups: z
    .array(
      z.strictObject({
        id,
        label: z.string().min(1),
        description: z.string().min(1),
        domains: z.array(z.string().min(1)).min(1),
      }),
    )
    .min(1),
  profiles: z.record(
    z.string(),
    z.strictObject({
      definition_version: z.literal(1),
      title: z.string().min(1),
      kind: z.enum(["Price index", "Earnings", "Income"]),
      population: z.string().min(1),
      meaning: z.string().min(1),
      why: z.string().min(1),
      reading: z.string().min(1),
      limits: z.string().min(1),
    }),
  ),
});
export type IndicatorGuide = z.infer<typeof guideSchema>;
export type IndicatorProfile = IndicatorGuide["profiles"][string];
const contentSchema = z.strictObject({
  schema: z.literal("explorer-content/v1"),
  heading: z.string(),
  intro: z.string(),
  entry_points: z.array(
    z.strictObject({
      question: z.string(),
      description: z.string(),
      metric_id: id,
    }),
  ),
  investigations: z
    .array(
      z.strictObject({
        id,
        question: z.string().min(1),
        description: z.string(),
        recipe: recipeSchema,
        related: z.array(id),
      }),
    )
    .default([]),
  aliases: z.record(z.string(), z.array(z.string())),
  anchor_notes: z.record(z.string(), z.string()),
  indicator_guide: guideSchema.optional(),
});
const topologyRef = { metric_id: id, definition_version: z.literal(1) };
export const groupKindSchema = z.enum([
  "domain",
  "shared_input",
  "hypothesis",
  "recorded_comparison",
  "balance_sheet",
]);
export const topologySchema = z.strictObject({
  schema: z.literal("indicator-topology/v1"),
  release_id: releaseId,
  recorded_comparison_count: z.number().int().nonnegative(),
  within_measure_comparison_count: z.number().int().nonnegative(),
  groups: z.array(
    z.strictObject({
      id,
      kind: groupKindSchema,
      label: z.string().min(1),
      members: z.array(z.strictObject(topologyRef)).min(1),
    }),
  ),
  relations: z.array(
    z.strictObject({
      id,
      kind: z.enum([
        "derivation",
        "component",
        "benchmark",
        "contrast",
        "context",
      ]),
      label: z.string().min(1),
      why: z.string().min(1),
      limits: z.string().min(1),
      review: z.enum([
        "definition",
        "reviewed_comparison",
        "context_candidate",
      ]),
      participants: z
        .array(
          z.strictObject({
            ...topologyRef,
            role: z.enum([
              "numerator",
              "denominator",
              "output",
              "component",
              "whole",
              "peer",
            ]),
          }),
        )
        .min(2)
        .max(3),
      claim_dependencies: z.array(
        z.strictObject({
          claim_id: id,
          selections: z.array(selectionSchema).min(1),
        }),
      ),
    }),
  ),
});
export type IndicatorTopology = z.infer<typeof topologySchema>;
export type TopologyGroup = IndicatorTopology["groups"][number];
export type IndicatorRelation = IndicatorTopology["relations"][number];
export type TopologyLayer = z.infer<typeof groupKindSchema> | "reviewed";
export const packSchema = z.strictObject({
  schema: z.literal("app-evidence/v1"),
  release_id: releaseId,
  cutoff,
  catalog: z.array(measureSchema),
  selections: z.array(resultSchema),
  sources: z.record(z.string(), sourceSchema),
  content: contentSchema,
  topology: topologySchema.optional(),
});
export const manifestSchema = z.strictObject({
  schema: z.literal("app-releases/v1"),
  releases: z
    .array(
      z.strictObject({
        release_id: releaseId,
        cutoff,
        asset: z.string().regex(/^v\d{4}\.\d{2}(?:\.\d+)?\.json$/),
      }),
    )
    .min(1),
});
export type Measure = z.infer<typeof measureSchema>;
export type SelectionResult = z.infer<typeof resultSchema>;
export type Source = z.infer<typeof sourceSchema>;
export type Pack = z.infer<typeof packSchema>;
export type Content = z.infer<typeof contentSchema>;
export type Release = z.infer<typeof manifestSchema>["releases"][number];
export type InvestigationResult = {
  schema: "investigation-result/v1";
  release_id: string;
  cutoff: string;
  recipe: InvestigationRecipe;
  alignment_status:
    "native" | "matched" | "incompatible_periods" | "incomplete";
  interpretation: "exploratory";
  results: SelectionResult[];
};
export type SelectionCapabilities = {
  levels: Selection[];
  changes: Selection[];
};
