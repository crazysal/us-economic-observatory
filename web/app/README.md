# US Economic Observatory — application

WEB-02A established the cumulative application (M1); WEB-02B adds composable investigations; WEB-03-A1 adds the independent indicator library. This is not a public site. [Software architecture](../../docs/SOFTWARE_ARCHITECTURE.md) and [semantic contract](../../docs/SEMANTIC_EXPLORATION_CONTRACT.md) are canonical. [WEB-01](../worker-household/README.md) is a retained publishing prototype.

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
3. Open a curated question such as “Has pay kept up with prices?” Change just one baseline to see the exact-period check change; switch to native periods to keep differing windows visible. Add another indicator, replace a specific selection or remove it. Add the same indicator again to explore a different period (exact duplicates are disallowed).
4. Expand a card for its chart, evidence table and sources. Use the related perspective links to open a separate curated recipe. Edits remove the curated question framing; the previous recipe remains in browser history.
5. Refresh or open the copied URL on the same hosted app. It restores the vintage, order, all selections and alignment request. Download JSON (exact recipe, selected results, source records) or CSV (one row per selection, structured source metadata in a quoted JSON cell). Both exports contain exact selected values only, not the full chart history; denied rows have blank/null evidence and explicit dispositions. Use a keyboard, narrow screen and back/forward navigation.
6. A not-reviewed result is an evidence gap, not zero. No causal conclusions, live retrieval, new data clearance, re-publication or arbitrary transformations in this increment.

### Indicator library (WEB-03-A1)

- Open **Indicators**, choose an everyday topic or search “cost of living”, “groceries”, “hourly pay”, “house prices” or “interest rates”. Search opens a profile rather than modifying a selection. Browse starts with six editorial topic groups and the cleared-data list; filters enable the full catalog in bounded pages. Topic groups partition existing domains and are not statistical or causal relationships. More filters are limited to cleared definitions and authored profile attributes.
- A profile is release-qualified (for example, `/#/indicators/v2026.12/cpi`). It distinguishes an editorial explanation from the original catalog label, actual evidence, population, units and exact slot dispositions. Six profiles have curated meaning, relevance, reading guidance and limits. Remaining profiles expose safe catalog metadata only, with no invented definition, numeric value or publisher link. Check median income and mortgage as partial/reference-only examples.
- **Explore data** starts a new native-period investigation at the latest exact cleared level. Opening Indicators from a resolved comparison carries its existing `investigation/v1` recipe in the URL; the profile can return to that recipe or explicitly add the most recent unused cleared level. Order, periods, alignment and existing denied selections are preserved. Invalid or cross-release context cannot add. No silent edits, duplicate selection, stateful wizard or new analytical operators. Existing explorer search remains the direct composition path.
- The optional release-keyed `indicator_guide` in `web/content/explorer.json` contains editorial groups and six authored profiles, not numeric values; Python validates group partition and profile clearance, and the provider validates identity/clearance again. Earlier bundles without the guide remain readable. This extension changes app editorial metadata, not the immutable research/publication vintage. Review the [accepted source and first-slice ledgers](../../publication/v2026.12/README.md) and [consumer price methodology](https://www.bls.gov/cpi/questions-and-answers.htm).
- Desktop/mobile review: see the indicator library, CPI profile, partial household-income and reference-only screenshots from the app-review workflow. A2/A3 own relationships; B1 owns the composition redesign; C/D own authored investigation answers and serving. No new evidence or claim clearance is implied. Representative-reader comprehension remains a human acceptance task.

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
- New plain-language entry points, curated recipes, related IDs and aliases belong in `../content/explorer.json`, referencing canonical IDs. A new curated claim must be explicitly cleared and remain attached to exact evidence and scope.
- Test the actual production build, report limits, and keep source/chart labels and missing states visible. Do not interpret passing automation as independent evidence review or reader testing.
