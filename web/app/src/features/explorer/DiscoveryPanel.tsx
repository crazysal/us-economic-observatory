import type { Measure } from "../../domain/contracts";
import { measureStatus } from "../../components/evidence";
export function DiscoveryPanel({
  query,
  setQuery,
  domain,
  setDomain,
  only,
  setOnly,
  matches,
  domains,
  selectedIds,
  replacement,
  onCancel,
  composing,
  disabled,
  onOpen,
}: {
  query: string;
  setQuery: (s: string) => void;
  domain: string;
  setDomain: (s: string) => void;
  only: boolean;
  setOnly: (b: boolean) => void;
  matches: Measure[];
  domains: string[];
  selectedIds: string[];
  replacement?: string;
  onCancel: () => void;
  composing: boolean;
  disabled: boolean;
  onOpen: (m: Measure) => void;
}) {
  return (
    <aside className="discover" aria-label="Find an indicator">
      <h2>
        {replacement
          ? "Replace indicator"
          : composing
            ? "Add an indicator"
            : "Find an indicator"}
      </h2>
      {replacement && (
        <p className="subtle">
          Replacing {replacement}.{" "}
          <button className="share" onClick={onCancel}>
            Cancel replacement
          </button>
        </p>
      )}
      {composing && !replacement && (
        <p className="subtle">
          Choose a measure to add another selection; existing selections stay in
          place.
        </p>
      )}
      <label htmlFor="search">Search by topic or name</label>
      <input
        id="search"
        type="search"
        placeholder="e.g. rent, wages, students"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />
      <label htmlFor="domain">Topic</label>
      <select
        id="domain"
        value={domain}
        onChange={(e) => setDomain(e.target.value)}
      >
        <option value="">All topics</option>
        {domains.map((d) => (
          <option key={d}>{d}</option>
        ))}
      </select>
      <label className="check">
        <input
          type="checkbox"
          checked={only}
          onChange={(e) => setOnly(e.target.checked)}
        />{" "}
        Only indicators with cleared data
      </label>
      <p className="result-count" aria-live="polite">
        {matches.length} {matches.length === 1 ? "indicator" : "indicators"}
      </p>
      <ul className="measure-list">
        {matches.map((m) => (
          <li key={m.metric_id}>
            <button
              className={
                selectedIds.includes(m.metric_id) ? "measure active" : "measure"
              }
              disabled={disabled}
              onClick={() => onOpen(m)}
            >
              <span>
                {m.label}
                {selectedIds.includes(m.metric_id) && <small> · In view</small>}
              </span>
              <small>
                {m.domain} ·{" "}
                <span className={m.definition ? "available" : ""}>
                  {measureStatus(m)}
                </span>
              </small>
            </button>
          </li>
        ))}
      </ul>
      {!matches.length && (
        <p>No indicators match. Try a different topic or search.</p>
      )}
    </aside>
  );
}
