import type { Measure } from "./contracts";

const normalize = (s: string) =>
  s
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[^a-z0-9]+/g, " ")
    .trim();

/** Exact human phrases outrank partial tokens. Stable catalog order breaks ties. */
export function searchRank(
  query: string,
  m: Measure,
  aliases: string[],
  title?: string,
) {
  const q = normalize(query);
  if (!q) return 0;
  const names = [m.label, m.metric_id, title ?? ""].map(normalize);
  const synonyms = aliases.map(normalize);
  if (names.includes(q)) return 4;
  if (synonyms.includes(q)) return 3;
  const fields = [...names, ...synonyms, normalize(m.domain)];
  if (fields.some((field) => field.includes(q))) return 2;
  return q
    .split(" ")
    .every((term) => fields.some((field) => field.includes(term)))
    ? 1
    : -1;
}
