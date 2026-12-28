# ADM-01 — midpoint repository review (v2026.12)

Historical checkpoint, retained as of ADM-01. The tasks and pending status below reflect that time; the accepted integration and superseding Phase II plan are in [PLAN.md](../PLAN.md).

Baseline: [CH-05 PR #27](https://github.com/crazysal/us-economic-observatory/pull/27), merged at [873c21d](https://github.com/crazysal/us-economic-observatory/commit/873c21d34e6a0b702cc2edcf02d52b3da3faa3c4). Scope: [issue #28](https://github.com/crazysal/us-economic-observatory/issues/28). No new research, data updates, economic estimates or CH-06 execution.

## Where we stand

3 foundational packages and 5 of 12 chapters accepted (8 of the original 19 packages; integration and release still pending). The baseline has 158 tracked files, about 2.82 MB of file content. The repo is small enough to keep the current directory structure. Counts below are from the verified offline snapshots, not distinct global records.

| Chapter | Atomic series definitions | Observation/status rows | Source records | Claims | Transforms | SVGs |
|---|---:|---:|---:|---:|---:|---:|
| [CH-01](../research/v2026.12/CH-01/README.md) | 43 | 4,215 | 43 | 8 | 6 | 1 |
| [CH-02](../research/v2026.12/CH-02/README.md) | 76 | 257 | 99 | 12 | 8 | 6 |
| [CH-03](../research/v2026.12/CH-03/README.md) | 97 | 12,961 | 178 | 15 | 9 | 10 |
| [CH-04](../research/v2026.12/CH-04/README.md) | 94 | 5,856 | 259 | 16 | 10 | 11 |
| [CH-05](../research/v2026.12/CH-05/README.md) | 69 | 6,887 | 129 | 15 | 10 | 13 |
| **Total** | **379** | **30,176** | **708** | **66** | **43** | **41** |

All five builders execute offline with the pinned Python 3.12.16. Regenerated manifests, committed source/series/claims/transforms/preflight, committed derived tables and all 41 SVGs match exactly. CH-02's committed observations match; other normalized observation files are reconstructed and verified by manifest hash. CH-01's quarterly_metrics.csv is a generated-only table, not a missing source input. 22 observation rows are unavailable, 171 preliminary, 29,983 observed; there are no scenario rows. All 66 claims still carry ledger review_status=pending; PR acceptance is not separate independent verification of every claim. No retrospective claim status changes made.

## Structural findings and decisions

| Finding | Decision |
|---|---|
| Run config approved but root/directory READMEs, preflight and backlog retain bootstrap HOLD. | Update current docs, record accepted task/issues/PRs, remove competing backlog-level gate. Keep the run config, discovery/foundation historical evidence and accepted chapter files unchanged. |
| Old bootstrap and FND-01 checks assume HOLD and fail against the current repository. Their arithmetic spot checks do not constitute research validation. | Retire their entrypoints with an explicit historical-only message and retain original implementations in Git history. Active checks are the FND-02 tests and replay. |
| Five header templates are active schema fixtures; discovery catalogs still guide localized atomic preflight. GitHub issue/PR templates are useful. | Keep all. No extra global catalog, repeated chapter templates or artificial validation gates. |
| Chapter-local code isolates scope and supports exact historical reconstruction. But CH-03–05 repeat CSV/date math and the same SVG rendering primitives. | Extract reusable SVG primitives prospectively. Keep older renderers and chapter-specific transformations frozen. Reuse straightforward utilities as new chapters actually need them; do not create an abstraction for every calculation. |
| No single offline command assembled the accepted evidence; output layouts vary, including wide derived tables and long normalized bundles. | Add one orchestrator, inventory and a five-table chapter-qualified local export. Keep one normalized contract and no external runtime dependency. |
| Original source acquisition is chiefly manual and vintage-specific; paths and analysis dates are often hard-coded. Hashes certify frozen normalized inputs, not every underlying publisher file. | Preserve current reproducible baseline. Future vintage refresh needs reusable source adapters where proven useful, explicit release/cutoff/input paths and availability/rights evidence. No scheduler, generalized ETL or database now. |
| 258 observation rows refer to sources labeled reference_only. | Local replay export retains source rights, not permission to republish. Final release requires an explicit rights review and repository license decision, including derived values and figures. |

## Semantic integration: the most important open design issue

Exact collisions across the five snapshots: six reused series IDs (A229RC0, CPIAUCSL, DRSFRMACBS, MDSP, MEHOINUSA646N, POPTHM), 759 repeated observation IDs, 11 repeated source IDs and one repeated transform ID. Across 759 exact series/geography/period overlap groups, numeric values and status agree in all, but 203 have different vintage labels. This test deliberately does not assume unit/definition equivalence or that different geography labels mean the same place. For example, two chapters can legitimately identify CPI through different dated source rows; equal numbers do not establish identical vintages.

Keep release_id + chapter + local ID (and definition_version for series) as the export key. Later INT-01 creates a canonical indicator mapping by exact publisher selector, definition, geography and comparable period, including FIPS/state and metro/geography crosswalks where appropriate; reconcile source vintage and carry both lineage links. Do not silently deduplicate or rank sources by newest retrieval timestamp. Preserve observation status and comparable vintages; identify conflicting definitions and non-comparable rows. Derived wide tables often contain more measures than the normalized bundle; promote only selected dashboard metrics to an explicit catalog with unit, windows, transform lineage and citations. Do not make an independently calculated dashboard that can drift from the report.

## Target flow, without a redesign

Frozen per-run inputs → chapter builders → validated chapter bundles + figures/tables → local replay/qualified exports → INT-01 canonical indicator mapping and derived metrics → REL-01 shared report/dashboard/export outputs → REL-02 immutable release manifest.

For the **next actual vintage**: authorize new cutoff; reuse definitions and proven adapters; separate approved input paths from computation; use the same validation and chart modules and retain old releases. Compare as-published and restated series separately using the existing same-chapter vintage comparator where definitions permit. Do not recalculate a historical conclusion in place. For 2028 retrospective, compare distinct frozen release manifests, revisions and realized versus conditional scenarios.

## Rest of the study: maintain coverage, sharpen interfaces

No additional chapters required. These are emphasis points and integration handoffs, not new research or new gates. The original [plan](../PLAN.md) and [FND-01 gaps](../research/v2026.12/FND-01/open_gaps.csv) remain the scope basis.

| Work | Make sure it answers | Link to accepted work |
|---|---|---|
| CH-06 Prices | Essentials and upstream prices; wage-adjusted purchasing power; CPI vs PCE; rates of change vs price levels | CH-04 income and CH-05 rents; avoid duplicating those chapters' full analyses |
| CH-07 Investment | Domestic fixed investment vs global corporate cash PP&E and lease accounting; AI infrastructure and physical capacity, industrial production, corporate margins and headcount | CH-01 investment; CH-03 payrolls; CH-05 construction |
| CH-08 Resources | Utility bills and rates, physical electricity/fuel demand and generation, grid capacity, water; data-center estimates separately labeled | CH-05 utilities and CH-07 capacity |
| CH-09 Trade/materials | Raw/intermediate/finished goods, quantities vs prices, realized duties vs statutory tariffs, concentrated suppliers and trade balance | CH-06 pass-through; CH-07/08 physical inputs |
| CH-10 Banking/rates | Rate transmission, yield curve, Fed balance sheet; bank profits, deposits, liquidity, assets, losses and credit quality incl. CRE | CH-04 household credit and CH-05 mortgage/CRE exposure; avoid repeating local analysis |
| CH-11 Fiscal | Federal receipts/outlays/deficit/interest/debt and maturity, foreign aid vs overseas spending, state/local finances | CH-01 GDP denominator and CH-10 rates |
| CH-12 Markets | Price vs total returns, valuation/breadth, bonds/commodities, capital and external accounts, international comparison | CH-01 growth; CH-07 earnings; CH-09/11 trade/fiscal position |
| INT-01/02 | Reconcile shared indicators and stock/flow/period mismatches; competing explanations, evidence gaps, conditional scenarios with falsifiers | All chapters; no unsupported causal or cohort conversion inference |
| REL-01/02 | One rights-reviewed dataset/metric layer for PDF, dashboard, exports; checksummed release and independent claim/reproducibility review | All accepted inputs, with traceable provenance and revision history |

## Acceptance and reproducibility

From repository root, run the tests and replay commands in [tools/README](../tools/README.md). ADM-01 leaves the accepted chapter research, data, run config, validation implementation and SVGs untouched. The baseline is reproducible at the artifact level; independent validation of publisher retrievals, economic claims, licensing and the canonical integration layer remains outstanding. CH-06 remains held until the maintainer directs it.
