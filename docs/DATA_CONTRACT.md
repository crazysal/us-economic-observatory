# Data contract (v0, proposal; approved at G1)

The templates in data/ are headers only, not research results. FND-01/02 may amend the contract via their own PR before chapter execution.

## Source register
data/sources_template.csv:
source_id (unique), release_id, publisher, title, series_code, source_url, data_access_url, frequency, unit, geography, seasonal_adjustment, price_basis, data_vintage, release_date, retrieved_at_utc, source_status, redistribution_status, raw_ref, sha256, notes.

## Observations
data/observations_template.csv:
observation_id (unique), release_id, series_id, definition_version, geography_id, period_start, period_end, period_type, value, unit, scale, seasonal_adjustment, price_basis, status, release_date, vintage, source_id, raw_ref, transform_id, notes.
- ISO-8601 dates and UTC retrieval. Numeric value is blank for unavailable; no silent zeros. Use explicit unit/scale and stable geography codes.
- Status: observed, preliminary, derived, scenario, unavailable, not_applicable. Estimates and forecasts never masquerade as observed.
- Source_id foreign key. Raw source snapshots when allowed; otherwise a URL plus retrieval recipe/checksum as appropriate. Keep originals immutable. No credential-bearing URLs.
- Composite uniqueness on release_id/series_id/definition_version/geography/period/vintage/status where applicable. Units and period_type must agree with series definitions. A stable series_id denotes a defined concept; semantic changes require a definition_version bump or a new ID and an explicit comparability bridge. Raw row identity includes publisher vintage; release_id identifies the analysis snapshot, not the source vintage.
- Transform IDs connect derived rows to reproducible script/input versions and formula. Maintain dependencies for every calculated value.

## Claim ledger
research/claims_template.csv:
claim_id, release_id, task_id, claim_text, evidence_type, observation_ids, source_ids, transform_id, scope, uncertainty, review_status, review_note.
Separate factual evidence from interpretation. No claim can be published if its source or calculation cannot be reproduced. A claim may be withdrawn rather than silently changed.

## Stable series catalog
config/series_template.csv: series_id, definition_version, concept, publisher, series_code, frequency, unit, scale, seasonal_adjustment, price_basis, geography_scope, period_type, aggregation_rule, revision_policy, start_date, end_date, comparable_to, break_note.
Stable identifiers and versioned semantic definitions are shared across runs; FND-01/02 approve the catalog and migration rules.

## Folder conventions
Each chapter uses research/<release_id>/CH-xx/ with source/claim fragments and validation log; raw assets use data/raw/<publisher>/<series>/<source_vintage>/ when permitted; processed chapter artifacts use data/processed/<release_id>/CH-xx/. Figures use figures/<release_id>/CH-xx/ and report uses report/<release_id>/. Merged cross-chapter data belong to INT-01 within the specific release. Published manifests are stored in releases/<release_id>/ (not overwritten).
