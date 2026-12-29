import {
  recipeSchema,
  type InvestigationRecipe,
  type Selection,
} from "./contracts";
export const makeRecipe = (
  release: string,
  selection: Selection,
): InvestigationRecipe => ({
  schema: "investigation/v1",
  release_id: release,
  alignment: "native",
  selections: [selection],
});
export function encodeRecipe(recipe: InvestigationRecipe): string {
  return new URLSearchParams({
    view: JSON.stringify(recipeSchema.parse(recipe)),
  }).toString();
}
export function decodeRecipe(search: string): InvestigationRecipe | null {
  const raw = new URLSearchParams(search).get("view");
  if (raw === null) return null;
  if (raw.length > 16000) throw new Error("Investigation link too large");
  return recipeSchema.parse(JSON.parse(raw));
}
