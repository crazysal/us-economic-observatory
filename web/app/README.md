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

## Catalog topology (WEB-03-A2)

Open **Indicators → Explore catalog topology** (`/#/indicators/v2026.12/topology`), or follow **Explore this indicator in the catalog** from any profile. It is a catalog navigation/interpretation surface, not an economic graph or a new investigation. All 152 indicators are included, even when reference-only, withheld, blocked or unreviewed. Choose layers independently, examine the connected groups (components), search all indicators or a chosen component, and inspect individual memberships. Profile links preserve the selected layers/focus and the existing comparison recipe; layer toggles never change that recipe. An empty selected-layer set is valid and preserved in the URL.

The default layers are recorded research comparisons, shared literal chapter-qualified inputs, shared research-question membership, and catalog domain membership. Additional layers: balance sheet sector membership and curated relationships. Members of a structural group are projected into distinct undirected pairs only for counting/reachability. Duplicate pairs within a layer count once; a pair in multiple layers counts once in the union and once per participating layer for the layer-pair count. No self-pairs. Isolates are components of size one. The derivation relation projects input → output pairs only (not input ↔ input) for topology; its original joint roles are retained. No inference from paths or missing edges, no implied statistical association, causation, confidence or comparability.

| Selected layers | Unique pairs | Components | Largest component | Isolates |
| --- | ---: | ---: | ---: | ---: |
| Recorded comparisons | 8 | 144 | 3 | 138 |
| Shared inputs | 37 | 127 | 14 | 118 |
| Research questions | 514 | 50 | 58 | 44 |
| Domain membership | 742 | 16 | 18 | 0 |
| Balance sheet sectors | 8 | 146 | 3 | 142 |
| Default four layers | 964 | 3 | 134 | 0 |
| Default without domain | 533 | 42 | 73 | 37 |
| No layers | 0 | 152 | 1 | 152 |

Default components have sizes 134, 14 and 4; 1,301 layer-pair connections. Six of the 14 recorded comparison rows concern the same indicator, not a distinct pair. Eleven hundred-ish connections are not eleven hundred proven economic relationships. These release-specific figures are derived from the [INT-01 input ledgers](../../research/v2026.12/INT-01/) and independently asserted by tests, not fixed UI constants. A2 does not interpret the historical hypothesis assessments or release recorded comparison results.

Eight individually curated relation instances are separate from those membership groups: two definition/mechanical structures, four reviewed descriptive benchmark/contrast relations, and two context candidates (including a reference-only mortgage indicator). The [editorial registry](../content/indicator-relationships.json) identifies endpoints, roles, rationale, limits and exact reviewed claim dependencies. The generator checks textual-ledger hashes against the accepted manifest (LF-normalized text only), validates all IDs and reconstructs exact already-allowed selection references from the claim ledger; the runtime checks refs, roles and allowed selection dependencies again. For definitions see the [integrated dictionary](../../research/v2026.12/INT-01/metrics.csv) and [BLS November 2026 CPI table](https://www.bls.gov/news.release/archives/cpi_12102026.htm). The optional `indicator-topology/v1` projection within `app-evidence/v1` adds no observation values, raw input identifiers, source rights or newly reviewed claims; legacy packs without topology remain readable.

A2 deliberately uses a compact component summary and inspectable membership lists rather than a single force-directed hairball. A3 implements a separate interactive atlas with visual graph, path/subgraph exploration and selection affordances; B/C own analytical roles, computation and interpretation. Absence of a relationship never restricts the underlying recipe. Reader review remains necessary: try making sense of the three default components, disabling domain membership, finding an isolated measure and inspecting reference-only mortgage context. [Issue #61](https://github.com/crazysal/us-economic-observatory/issues/61).

## Economic atlas (WEB-03-A3)

Open **Indicators → Open economic atlas** (`/#/indicators/v2026.12/atlas`) or use the atlas links in the topology summary and indicator profiles. The full release dictionary is available immediately, including metadata-only indicators. The A2 independent layer/component summary remains available. On narrow screens, **Graph controls** expands the filters while leaving the canvas visible first.

1. Start with domain groups and group-aware connections. Use **Layout** for domain, connected-component or relaxed connectivity positioning; choose **All projected edges** and **All layers** to expose the complete multirelational projection. Switch off individual layers/curated edge types or hide individual witnesses/nodes. The count row is computed for the current canvas, not hardcoded A2 counts (the atlas also enables curated relations by default). Try **No layers**: all 152 indicators remain, now isolated.
2. Drag a node, pan the background, wheel/pinch to zoom, use +/−, Fit view, Center focus or Reset positions. Search the full catalog and add a metric to the current view. The inspector shows its availability, profile and structural/curated witnesses. Read relation roles, reasoning, reviewed dependencies and limitations. Gray nodes are metadata-only, not filtered out by default. Non-canvas indicator list and keyboard navigation are alternatives.
3. Isolate one domain, component, 1–3-hop neighborhood or selected subset; expand neighbors. Find a shortest undirected path between two endpoints, inspect its hop witnesses, and optionally select its indicators. Inspect and isolate focused triangles (three connected pairs); a group alone can create a triangle. Layout or reachability is never evidence of correlation or causation. Joint definitions retain original roles and are not expanded to artificial input–input edges.
4. Add a hypothesis between any two different existing indicators, label it, optionally specify a proposed direction, then edit or delete it from its inspector. Your local hypotheses are visibly separate from curated evidence; hiding a frozen relation only changes visibility. Select ingredients independently of connectivity and numeric availability. The selection tray is not the visible view; filters never silently remove selected ingredients.
5. **Continue to composition** transfers the selected graph as `investigation-topology/v1` (`graph` in the hash URL). Active applicable registry witnesses and selected local hypotheses travel with versioned metric IDs; joint derivations require all participants. Read the transferred connection list, return to the atlas, or clear the topology. Context-only nodes stay available for investigation rationale. Explicitly add numerically eligible indicators through the existing comparison mechanism if desired; nothing in A3 chooses dates, axes, transforms, dependent variables or values. A current `view` recipe remains unchanged. Reload/share preserves the transferred graph, not drag positions or hidden/unselected draft objects. No graph data is published or sent to a backend.

A3 implements the user-approved dynamic hybrid workbench, not an automated empirical network or a finished B/C/D workflow. The bounded connectivity layout and triangle/path inspection are intentionally modest first algorithms. The full graph is usable but dense; grouping, filters, zoom and inspection are part of the intended interaction. Manual feedback on desktop and touch exploration remains required before merging the stacked branches. See [issue #60](https://github.com/crazysal/us-economic-observatory/issues/60), the [A3 experience decision](../../docs/EXPERIENCE_SPEC.md#a3-implementation-decision-the-economic-atlas-as-a-graph-workbench) and [architecture](../../docs/SOFTWARE_ARCHITECTURE.md#web-03-a3-interactive-atlas-local-graph-state-and-topology-handoff).
