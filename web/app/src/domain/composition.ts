import {
  recipeSchema,
  selectionKey,
  type InvestigationRecipe,
  type Selection,
} from "./contracts";
import { makeRecipe } from "./recipe";

export function compose(
  recipe: InvestigationRecipe | null,
  release: string,
  selection: Selection,
  index?: number,
): InvestigationRecipe {
  if (!recipe) return recipeSchema.parse(makeRecipe(release, selection));
  if (recipe.release_id !== release)
    throw new Error("Evidence release changed.");
  if (index !== undefined && !recipe.selections[index])
    throw new Error("Selection no longer exists.");
  const selections = [...recipe.selections];
  if (index === undefined) selections.push(selection);
  else selections[index] = selection;
  if (selections.length > 24)
    throw new Error("An investigation supports up to 24 selections.");
  if (new Set(selections.map(selectionKey)).size !== selections.length)
    throw new Error(
      "That exact indicator, period and view is already selected.",
    );
  return recipeSchema.parse({ ...recipe, selections });
}

export function removeSelection(
  recipe: InvestigationRecipe,
  index: number,
): InvestigationRecipe | null {
  if (!recipe.selections[index]) throw new Error("Selection no longer exists.");
  const selections = recipe.selections.filter((_, i) => i !== index);
  return selections.length
    ? recipeSchema.parse({ ...recipe, selections })
    : null;
}

/** Canonical comparison is order-sensitive but independent of JSON property ordering. */
export function sameRecipe(
  a: InvestigationRecipe,
  b: InvestigationRecipe,
): boolean {
  return (
    a.release_id === b.release_id &&
    a.alignment === b.alignment &&
    a.selections.length === b.selections.length &&
    a.selections.every(
      (s, i) => selectionKey(s) === selectionKey(b.selections[i]!),
    )
  );
}
