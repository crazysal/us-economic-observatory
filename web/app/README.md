# US Economic Observatory — application

WEB-02A is the first cumulative application increment (M1), not a public site. [Software architecture](../../docs/SOFTWARE_ARCHITECTURE.md) and [semantic contract](../../docs/SEMANTIC_EXPLORATION_CONTRACT.md) are canonical. [WEB-01](../worker-household/README.md) is a retained publishing prototype.

## Run locally

Prerequisites: Python 3.12, Node 24/npm (Node >=22.12; lockfile authoritative). From repo root:

```sh
cd web/app
npm ci
npm run dev
```

Open the local address printed by Vite. The dev/build scripts generate reviewed evidence first; no remote source requests. For a production-style preview:

```sh
npm run build
npm run preview
```

Serve `dist/` using any local static HTTP server; the app intentionally does not run via `file://`. Relative assets + hash routes work under a repository subdirectory. No public hosting configured or authorized.

## Review journey

1. Search wages, housing, grocery prices, or technology/student topics. Check all-topics vs cleared-only.
2. Open private hourly earnings, change observation from 2026 to 2025. Change to percent change, select an earlier reviewed baseline; inspect actual endpoint/anchor dates and eligibility. Try another topic or exact unavailable slot (median household income 2026). Only approved levels and frozen comparisons are shown; default is latest eligible level, not latest calendar year.
3. Use the evidence table and publisher/source panel; change baseline, refresh or open the copied URL on the same hosted app. It restores the vintage and selections. Use a keyboard, narrow screen and back/forward navigation.
4. A not-reviewed result is an evidence gap, not zero. No causal conclusions, live retrieval, multi-measure editing, re-publication or arbitrary transformations in this increment.

## Validation

```sh
npm test                   # actual Python-reference parity, safe provider/links
npm run build              # typecheck + production output
npx playwright install chromium
npm run test:e2e            # desktop and mobile, production preview
# Optional on an existing compatible browser install:
# CHROMIUM_PATH=/path/to/chromium npm run test:e2e
```

From repo root: `python -m unittest discover -s tests` and `python -m tools.check_architecture`. The build exports six numerically approved metrics and metadata for 152. The runtime contract separately validates bundle shape and eligible lineage; the Python gate is authoritative. Do not edit generated JSON to add observations. Use exact reviewed sources and update the publication ledger via a separate scoped review when expanding numeric coverage.

## Development

- UI calls `EvidenceProvider` only; no per-page fetch, CSV reads, hardcoded figures, derivation or metric-year switches.
- New plain-language entry points/aliases belong in `../content/explorer.json`, referencing canonical IDs. A new curated claim must be explicitly cleared and remain attached to exact evidence and scope.
- Test the actual production build, report limits, and keep source/chart labels and missing states visible. Do not interpret passing automation as independent evidence review or reader testing.
