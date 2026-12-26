# Data contract (v1, FND-02 proposal; approved at G1)

The templates are headers only, not research results. The discovery catalogs are not source registers or atomic definitions. The v1 local bundle interface and validation commands are documented in [chapter preflight](CHAPTER_PREFLIGHT.md). No real source acquisition is authorized by this proposal.

## Source register
data/sources_template.csv:
source_id (unique), release_id, publisher, title, series_code, source_url, data_access_url, frequency, unit, scale, geography, seasonal_adjustment, price_basis, data_vintage, release_date, available_at_utc, availability_ref, retrieved_at_utc, source_status, redistribution_status, raw_ref, sha256, notes.

- A source row is one exact publisher series, geography, vintage and release, with the same unit and scale as its atomic definition. `available_at_utc` is the known release instant or conservative documented upper bound of availability (never guess midnight); `availability_ref` locates evidence. Retrieval can occur later. If evidence cannot establish availability by cutoff, mark the series unavailable or defer it; a current mutable URL is not proof.
- `redistribution_status`: permitted, reference_only, synthetic. Bundle local permitted files under raw/ with SHA-256; reference-only sources use an HTTPS evidence locator instead of a copied raw file. Exact rights and evidence are human-reviewed.

## Observations
data/observations_template.csv:
observation_id (unique), release_id, series_id, definition_version, geography_id, period_start, period_end, period_type, value, unit, scale, seasonal_adjustment, price_basis, status, release_date, vintage, source_id, raw_ref, transform_id, notes.
- ISO-8601 dates and UTC retrieval. Numeric value is blank for unavailable; no silent zeros. Use explicit unit/scale and stable geography codes.
- Status: observed, preliminary, derived, scenario, unavailable, not_applicable. Estimates and forecasts never masquerade as observed.
- Source_id foreign key. Raw source snapshots when allowed; otherwise a URL plus retrieval recipe/checksum as appropriate. Keep originals immutable. No credential-bearing URLs.
- The raw data may contain multiple publisher vintages. A chapter selects exactly one observation/status per release_id/series_id/definition_version/geography/period for its analytical snapshot, and exactly one semantic version per series_id. The validator rejects duplicates even if vintage/status differs; no silent newest-value selection. Units and period_type must agree with series definitions. A stable series_id denotes a defined concept; semantic changes require a definition_version bump or a new ID and an explicit comparability bridge. Raw row identity includes publisher vintage; release_id identifies the analysis snapshot, not the source vintage.
- Transform IDs connect derived rows to reproducible script/input versions and formula. Maintain dependencies for every calculated value. `data/transforms_template.csv` records transform_id, method, version, code_ref, parent_observation_ids (semicolon-separated), parameters_json, notes. The validator checks references and cycles; chapter tests and review verify actual transform logic.

## Claim ledger
research/claims_template.csv:
claim_id, release_id, task_id, claim_text, evidence_type, observation_ids, source_ids, transform_id, scope, uncertainty, review_status, review_note.
Separate factual evidence from interpretation. No claim can be published if its source or calculation cannot be reproduced. A claim may be withdrawn rather than silently changed.

## Stable series catalog
config/series_template.csv: series_id, definition_version, concept, publisher, series_code, frequency, unit, scale, seasonal_adjustment, price_basis, geography_scope, period_type, aggregation_rule, revision_policy, start_date, end_date, comparable_to, break_note.
Stable identifiers and versioned semantic definitions are shared across runs; chapter preflight resolves FND-01 discovery rows into this atomic header. A changed definition requires a new version; no automated bridge is inferred. `scale` is a positive numeric multiplier (e.g. 1000 for thousands); all exact semantic fields must agree. Frequency describes interval (monthly, quarterly, annual, weekly, daily, fiscal_year, academic_year, irregular); period_type describes measure (stock, flow, flow_rate, rate, index, duration). Forecasts use scenario status, not a special measurement type. Derived rows retain their actual measurement type.

## Folder conventions
Each chapter uses research/<release_id>/CH-xx/ with source/claim fragments and validation log; raw assets use data/raw/<publisher>/<series>/<source_vintage>/ when permitted; processed chapter artifacts use data/processed/<release_id>/CH-xx/. Figures use figures/<release_id>/CH-xx/ and report uses report/<release_id>/. Merged cross-chapter data belong to INT-01 within the specific release. Published manifests are stored in releases/<release_id>/ (not overwritten).
