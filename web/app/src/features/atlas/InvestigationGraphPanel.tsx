import { Link } from "react-router-dom";
import type {
  Content,
  IndicatorTopology,
  Measure,
} from "../../domain/contracts";
import { atlasWitnesses, type InvestigationTopology } from "../../domain/atlas";

export function InvestigationGraphPanel({
  draft,
  topology,
  catalog,
  content,
  search,
  onAdd,
  disableAdd,
  onClear,
}: {
  draft: InvestigationTopology;
  topology: IndicatorTopology;
  catalog: Measure[];
  content: Content;
  search: string;
  onAdd: (m: Measure) => void;
  disableAdd: boolean;
  onClear: () => void;
}) {
  const map = new Map(catalog.map((m) => [m.metric_id, m]));
  const name = (id: string) =>
    content.indicator_guide?.profiles[id]?.title ?? map.get(id)?.label ?? id;
  const selected = new Set(draft.nodes.map((n) => n.metric_id));
  const witnesses = atlasWitnesses(topology).filter((w) =>
    draft.witnesses.includes(w.key),
  );
  const q = new URLSearchParams(search);
  return (
    <section
      className="investigation-graph-panel"
      aria-label="Current investigation topology"
    >
      <div className="atlas-panel-heading">
        <div>
          <h2>Current investigation topology</h2>
          <p>
            Your graph selection · {draft.nodes.length} indicators ·{" "}
            {witnesses.length} registry connections/groups ·{" "}
            {draft.hypotheses.length} unreviewed hypotheses.
          </p>
        </div>
        <div className="atlas-inline-actions">
          <Link
            className="topology-action"
            to={{
              pathname: "/indicators/" + draft.release_id + "/atlas",
              search: q.toString(),
            }}
          >
            Return to economic atlas →
          </Link>
          <button onClick={onClear}>Clear graph selection</button>
        </div>
      </div>
      <p>
        These ingredients are independent of the numerical comparison below. No
        dates, operations or observations have been selected by importing the
        graph. Reference-only indicators remain part of the topology.
      </p>
      <div className="investigation-graph-ingredients">
        {draft.nodes.map((ref) => {
          const m = map.get(ref.metric_id)!;
          const canUse = m.slots.some((s) => s.disposition === "allow");
          return (
            <article key={ref.metric_id}>
              <strong>{name(ref.metric_id)}</strong>
              <small>
                {m.domain} ·{" "}
                {canUse ? "Data available" : "No cleared numerical data"}
              </small>
              {canUse ? (
                <button disabled={disableAdd} onClick={() => onAdd(m)}>
                  Add to numerical comparison
                </button>
              ) : (
                <span className="topology-tag">Context only</span>
              )}
            </article>
          );
        })}
      </div>
      <details>
        <summary>Inspect transferred connections</summary>
        {!witnesses.length && !draft.hypotheses.length && (
          <p>
            No selected connections. These indicators may still form an
            investigation.
          </p>
        )}
        <ul>
          {witnesses.map((w) => (
            <li key={w.key}>
              <strong>{w.label}</strong> ·{" "}
              {w.members
                .filter((id) => selected.has(id))
                .map(name)
                .join(" / ")}{" "}
              <small>
                (
                {w.type === "group"
                  ? "Structural membership"
                  : "Curated relationship"}
                )
              </small>
            </li>
          ))}
          {draft.hypotheses.map((h) => (
            <li key={h.id}>
              <strong>{h.label}</strong> · {name(h.from)}{" "}
              {h.directed ? "→" : "—"} {name(h.to)}{" "}
              <small>(Your hypothesis · unreviewed, not evidence)</small>
            </li>
          ))}
        </ul>
      </details>
    </section>
  );
}
