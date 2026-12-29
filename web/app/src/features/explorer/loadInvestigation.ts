import type { EvidenceProvider } from "../../data/port";
import {
  resultSchema,
  selectionKey,
  type InvestigationRecipe,
  type InvestigationResult,
  type Measure,
  type SelectionResult,
  type SelectionCapabilities,
  type Source,
} from "../../domain/contracts";
import { sameRecipe } from "../../domain/composition";

export type Detail = {
  measure?: Measure;
  result: SelectionResult;
  history: SelectionResult[];
  sources: Source[];
  options: SelectionCapabilities;
};
export type InvestigationView = {
  resolved: InvestigationResult;
  details: Detail[];
};

export async function loadInvestigation(
  provider: EvidenceProvider,
  recipe: InvestigationRecipe,
): Promise<InvestigationView> {
  const resolved = await provider.resolveInvestigation(recipe);
  if (
    !sameRecipe(recipe, resolved.recipe) ||
    resolved.release_id !== recipe.release_id ||
    resolved.results.length !== recipe.selections.length ||
    resolved.results.some(
      (r, i) =>
        selectionKey(r.selection) !== selectionKey(recipe.selections[i]!),
    )
  )
    throw new Error(
      "Evidence response does not match the requested investigation.",
    );
  const details = await Promise.all(
    resolved.results.map(async (raw) => {
      const result = resultSchema.parse(raw);
      const selection = result.selection;
      const ref = {
        release_id: recipe.release_id,
        metric_id: selection.metric_id,
      };
      const [measure, options] = await Promise.all([
        provider.getMeasure(ref),
        provider.getCapabilities(ref),
      ]);
      const relevant =
        selection.operation === "level"
          ? options.levels
          : selection.operation === "frozen_percent_change"
            ? options.changes.filter(
                (s) =>
                  "anchor_year" in s && s.anchor_year === selection.anchor_year,
              )
            : [];
      const history =
        result.disposition === "allow" && relevant.length
          ? (
              await provider.resolveInvestigation({
                ...recipe,
                alignment: "native",
                selections: relevant,
              })
            ).results.map((r) => resultSchema.parse(r))
          : [];
      const ids = [
        ...new Set([result, ...history].flatMap((r) => r.source_ids)),
      ];
      const sources = await Promise.all(
        ids.map((id) => provider.getSource(recipe.release_id, id)),
      );
      if (sources.some((s) => !s))
        throw new Error("Evidence source is missing.");
      return {
        measure,
        options,
        result,
        history,
        sources: sources as Source[],
      };
    }),
  );
  return { resolved, details };
}
