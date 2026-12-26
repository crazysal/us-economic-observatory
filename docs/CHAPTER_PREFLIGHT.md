# Chapter preflight and local vintage bundle (FND-02)

## Boundary
FND-01's 160 discovery metric definitions/families are a work list, not ingestible observations. FND-02 supplies one standard-library Python 3.12.16 interface (no installed Python packages required) for locally validating, staging, verifying and comparing chapter bundles. There is no network acquisition, scheduler, provider-specific connector, generalized ETL, or release publication in this package.

G1 requires maintainer acceptance of FND-02. Before chapter execution, the maintainer authorizes the run and chapter separately. The inaugural v2026.12 run is approved; each chapter still requires explicit authorization. Each chapter works on its own issue/branch/PR and submits its localized **preflight first** for review before collecting actual values. Preflight approval can be a review/decision on the same chapter PR; do not self-approve or pretend a file flag proves approval. After approval, chapter code may fetch public sources by an appropriate method and normalize into this format. Do not modify another chapter's paths. New shared infrastructure changes are separate reviewed work packages.

## What a chapter must resolve
1. Select core families relevant to its question, splitting every grouped metric into atomic definitions with one unit, positive numeric scale, period type, frequency, basis and geography universe. Use stable series IDs and versions; choose exact publisher codes or unambiguous table/row/field query selectors. Do not copy the discovery CSV as a valid input.
2. Verify the definition, coverage interval, publication lag, historical revisions, and rights; document direct publisher evidence, comparability breaks, decision for each gap, and exact geography IDs. For FY/AY/irregular periods, define actual publisher interval boundaries; no inferred alignment. Use publisher rights and availability evidence, not an API-access assumption.
3. Record dated, reproducible acquisition recipes and versioned chapter transforms in its evidence pack. Capture permitted raw bytes/hashes or an immutable public locator with checksum if available. Reference-only assets never enter the bundle as copied raw files; check whether even derived or reported values may legally be shared. A date-only publisher announcement must have a defensible conservative availability bound (e.g. end of documented local publication date), not assumed midnight. If evidence does not establish availability by cutoff, hold/mark unavailable, never import a later data vintage.
4. Submit `preflight.json` and `series.csv` with evidence for review. An approved real run uses `gate: "APPROVED"` and `preflight.approval_status: "approved"` with the actual PR/issue review URL as `approval_ref`; maintainers authorize these externally. The tool enforces the flags, not the authenticity of GitHub approval or evidence.
5. After approval and actual acquisition, validate local fragments; address rejected observations, explicitly record missing/status rows, reconcile totals and parent lineages, stage exactly one chapter snapshot per release. A failed preflight means no collection/reporting for the affected series.

## Input bundle
A strict local directory with seven files and optional `raw/` assets referenced by sources:
- `run.json`: approved run config, schema_version=1, release_id, cutoff with timezone offset, timezone, previous_release, run_kind, methodology_version, gate. The cutoff is the instant governing availability, not retrieval. Synthetic demos use run_kind=synthetic, gate=HOLD.
- `preflight.json`: schema_version=1, release_id, chapter=CH-xx, mode=real or synthetic, approval_status, approval_ref for real; series list.
- `series.csv`: header from `config/series_template.csv`. Atomic definitions only, one active semantic version per series in a chapter bundle; explicit start/end coverage. Machine-supported optional aggregation rules: sum_nsa, mean_saar, end_period (see below). Other rule descriptions are allowed but not evaluated by the generic window transform.
- `sources.csv`: header from `data/sources_template.csv`. One source_id per exact publisher selector/geography/vintage/release/availability; timestamp UTC, release date publisher date. The source register is not the discovery catalog. Status: observed, preliminary, scenario, unavailable, not_applicable. Rights: permitted, reference_only, synthetic. A raw_ref under raw/ requires matching SHA-256 and permitted/synthetic rights; public HTTPS external immutable refs may carry a checksum but are not fetched. Source row for unavailable/no observation must identify the dated evidence supporting the missingness.
- `observations.csv`: header from `data/observations_template.csv`. One selected observation/status per exact series/version/geography/period; no automatic selection among vintage candidates. Unit/scale/period type/adjustment/price basis/selector/vintage/release/raw ref must agree with definition/source. Blank numeric value only for unavailable/not_applicable, with explanatory notes. Observed or preliminary period ends cannot extend past cutoff or source release date. A forward period is permitted only for a labeled scenario, not an observed value.
- `transforms.csv`: header from `data/transforms_template.csv`. One ID, method, version, code_ref (versioned chapter script/commit or equivalent), semicolon-separated parent observation IDs, JSON object parameters. Derived rows link transforms; parent references must exist and no cycles. For cross-source chapter-derived values, include a chapter-generated derivation source record matching the atomic derived series, plus parent observation IDs and their source rows in the same bundle; cite immutable inputs. The validator verifies provenance structure, not the correctness of arbitrary scripts or the completeness of uncertainty propagation.
- `claims.csv`: header from `research/claims_template.csv`. Claim IDs and references to source/observation/transform IDs. This is a traceability check, not truth or independent claim review.

Real preflight entry example (placeholders only; not a source approval):
```json
{
  "series_id": "chapter_metric",
  "definition_version": "1",
  "source_key": "reviewed_discovery_family_or_new_documented_source",
  "selector": "exact publisher series or table-row selector",
  "geographies": ["US"],
  "redistribution_status": "reference_only",
  "vintage_strategy": "retrieve dated release archive; preserve exact timestamp and checksum/locator",
  "coverage_note": "exact range and definition-break limitations documented in series.csv",
  "definition_evidence_url": "https://example.invalid/definition",
  "vintage_evidence_url": "https://example.invalid/archive",
  "rights_evidence_url": "https://example.invalid/terms"
}
```
Each chapter expands its own families, chooses stable geography IDs, and records the exact selector and vintage proof. No global speculative metadata lookup is required. The contract rejects mixed period_type/units and discovery version labels. Unreviewed files, symlinks and path escapes are rejected.

## Commands
From repository root with the pinned interpreter, use the synthetic demo only until authorization:
```sh
python -m unittest discover -s tests -v
python -m tests.fixtures.build_vintages build/fnd02-demo/inputs
python tools/vintage.py validate build/fnd02-demo/inputs/before
python tools/vintage.py freeze build/fnd02-demo/inputs/before build/fnd02-demo/snapshots
python tools/vintage.py freeze build/fnd02-demo/inputs/after build/fnd02-demo/snapshots
python tools/vintage.py verify build/fnd02-demo/snapshots/synthetic/v2000.02/CH-01
python tools/vintage.py compare \
  build/fnd02-demo/snapshots/synthetic/v2000.02/CH-01 \
  build/fnd02-demo/snapshots/synthetic/v2000.04/CH-01 \
  --series synthetic_widget_output --geography SYNTH \
  --old-period 2000-01-01 2000-01-31 --new-period 2000-03-01 2000-03-31
```
The fixture is intentionally fictitious. Its February publication contains January=100 (preliminary), April publication revises January to 102 and gives March=112. Comparison reports the as-published change, later-vintage period change and revision delta separately, with the three source observations, period, definition, vintage and release timestamps. It never writes into either snapshot.

Staging uses the explicit output root with `synthetic/<release_id>/<chapter>` or `staged/<release_id>/<chapter>` namespace. Files are copied, checked, and recorded in a versioned manifest with file hashes, byte counts, cutoff, previous release, tool hash and Python version. Existing snapshot directory is rejected; incomplete or tampered file inventories fail verification. Repeated demonstrations must use a fresh output path. Do not use a live releases/ directory as the demo destination. Staging is not signed or WORM storage, not an independently reviewed release manifest, and has no production back-end.

The optional `window` CLI accepts a verified snapshot, series, geography and inclusive aligned date range. It supports only explicitly opted-in complete monthly/quarterly windows:
- `sum_nsa` for NSA flows, e.g. matched YTD or rolling 12-month totals.
- `mean_saar` for SAAR flow rates, not sums of annualized levels.
- `end_period` for stocks, no summing balances.
No missing period or scenario value is filled. Output is a derived value with parent IDs and vintages; a chapter must register and review it before using it as a claim. No broad arbitrary ratio, chain-dollar or interpolation engine. Weighted rates, price deflation, GDP components, fiscal/academic windows, normalization and rebasing remain chapter-owned until a shared use case warrants a reviewed transform.

## Retrospective limitations
The comparison tool emits only absolute deltas of measured or derived levels with matching semantic definitions across snapshots. It does not infer comparable periods or bridge changed definitions. Preliminary status remains visible; missing/noncomparable deltas are null, not zero. Within a later snapshot, a same-definition restated period comparison may still be available when cross-vintage comparison is not. Later source snapshots must not replace earlier publication history. Publication tags, comprehensive vintage/rights sign-off, full release manifest and separate reviewer remain G4 work. The code cannot certify the authenticity of source evidence, the correctness of chapter calculations, or source licensing.
