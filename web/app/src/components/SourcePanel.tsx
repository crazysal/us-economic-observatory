import type { Measure, SelectionResult, Source } from "../domain/contracts";
export function SourcePanel({
  definition,
  sources,
  result,
}: {
  definition: NonNullable<Measure["definition"]>;
  sources: Source[];
  result: SelectionResult;
}) {
  const grouped = new Map<string, Source[]>();
  for (const s of sources) {
    const key = JSON.stringify([
      s.url,
      s.series_code,
      s.locator,
      s.release_date,
    ]);
    grouped.set(key, [...(grouped.get(key) ?? []), s]);
  }
  return (
    <details className="evidence-details" open>
      <summary>Definition and sources</summary>

      <p>
        <strong>Scope:</strong> {definition.geography} · {definition.frequency}{" "}
        · {definition.seasonal_adjustment} · {definition.price_basis}
      </p>
      <a href={definition.method_url} target="_blank" rel="noreferrer">
        Original publisher methodology / table
      </a>
      <p>{definition.method_locator}</p>
      {[...grouped.values()].map((group) => {
        const s = group[0]!;
        return (
          <div className="source" key={s.id}>
            <a href={s.url} target="_blank" rel="noreferrer">
              {s.publisher}
            </a>
            <p>
              {s.series_code} · {s.locator} · publisher release {s.release_date}
            </p>
            {group.map((g) => (
              <div key={g.id}>
                <a href={g.research_url} target="_blank" rel="noreferrer">
                  Research provenance: {g.id}
                </a>
              </div>
            ))}
          </div>
        );
      })}
      <details>
        <summary>Selection provenance</summary>
        <p>Field: {result.field_id ?? "Not available"}</p>
        <p>Observation refs: {result.observation_refs.join("; ") || "None"}</p>
        <p>Canonical refs: {result.canonical_refs.join("; ") || "None"}</p>
      </details>
    </details>
  );
}
