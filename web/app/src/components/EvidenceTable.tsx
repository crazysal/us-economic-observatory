import type { SelectionResult } from "../domain/contracts";
import { formatValue, periodLabel } from "./evidence";
export function EvidenceTable({
  rows,
  unit,
  selectedField,
  isChange,
  label,
}: {
  rows: SelectionResult[];
  unit: string | null;
  selectedField: string | null;
  isChange: boolean;
  label: string;
}) {
  return (
    <details className="evidence-details">
      <summary>View exact observations and periods</summary>
      <div className="table-scroll">
        <table>
          <caption>
            {label} · {unit}
          </caption>
          <thead>
            <tr>
              <th scope="col">Period</th>
              {isChange && <th scope="col">Anchor</th>}
              <th scope="col">Value</th>
              <th scope="col">Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr
                key={r.field_id}
                className={r.field_id === selectedField ? "selected-row" : ""}
              >
                <td>{periodLabel(r.period)}</td>
                {isChange && <td>{periodLabel(r.anchor_period)}</td>}
                <td>{formatValue(r.value!, r.unit)}</td>
                <td>{r.observation_status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}
