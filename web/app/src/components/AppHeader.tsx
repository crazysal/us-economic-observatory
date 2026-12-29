import { Link } from "react-router-dom";
import type { InvestigationRecipe, Release } from "../domain/contracts";
import { encodeRecipe } from "../domain/recipe";

export function AppHeader({
  release,
  indicators,
  context,
  graph,
}: {
  release?: Release;
  indicators?: boolean;
  context?: InvestigationRecipe;
  graph?: string;
}) {
  const q = new URLSearchParams(context ? encodeRecipe(context) : "");
  if (graph) q.set("graph", graph);
  return (
    <header className="topbar">
      <div className="brand">
        <span className="brandmark" aria-hidden="true">
          <i />
          <i />
          <i />
        </span>
        <div>
          <strong>US Economic Observatory</strong>
          <span>Independent evidence exploration</span>
        </div>
      </div>
      <nav className="app-nav" aria-label="Main navigation">
        <Link
          to="/"
          aria-current={!indicators && !context ? "page" : undefined}
        >
          Questions
        </Link>
        <Link
          to={{
            pathname: release
              ? "/indicators/" + release.release_id
              : "/indicators",
            search: q.toString(),
          }}
          aria-current={indicators ? "page" : undefined}
        >
          Indicators
        </Link>
      </nav>
      <span className="vintage">
        {release ? (
          <>
            Evidence <strong>{release.release_id}</strong>
          </>
        ) : (
          "Loading evidence"
        )}
      </span>
    </header>
  );
}
