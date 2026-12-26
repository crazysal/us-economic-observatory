# FND-01 — source inventory and inherited-claim audit
Run v2026.12 · [issue #3](https://github.com/crazysal/us-economic-observatory/issues/3) · dependency [ADM-00 PR #2](https://github.com/crazysal/us-economic-observatory/pull/2), merged at e26247c. Maintainer authorized this work package on December 26, 2026. No subsequent package or ingestion is authorized. The run cutoff is 2026-12-26 23:59:59 Pacific. This is a discovery/audit pack, not a completed economic report or frozen observation dataset.

## Contents and handoff
| Artifact | Purpose |
|---|---|
| [Source catalog](../../../config/source_catalog.csv) | 82 reusable publisher/data-family entries, direct evidence/access locators, typical (not guaranteed) lag, vintage strategy and conservative redistribution status. |
| [Series catalog](../../../config/series_catalog.csv) | 160 proposed metrics/metric families across CH-01–12; source keys, table/series selectors, frequency, units, geography, comparison rules and definition version. |
| [Metadata checks](metadata_checks.csv) | Direct FRED series page/title discovery and failures; no observation API requests or data export. |
| [Inherited claim audit](inherited_claim_audit.csv) | 35 normalized lead groups: source URLs, exact table/section where located, disposition, correction and follow-up. These are author triage, not independent acceptance or publishable claim ledger entries. |
| [Open gaps](open_gaps.csv) | 18 explicit missing dimensions/coverage, source-rights, and vintage/definition blockers; owners by chapter. |
| [Structural check](../../../tools/check_fnd01.py) | Offline catalog/key/coverage/hold checks and small claim-audit arithmetic spot checks. Not the FND-02 validation engine. |

## Interpretation of the inventories
The source catalog is **not** data/sources_template.csv populated with per-observation provenance: source_key is a reusable publisher-family identifier, and source_id in the observation contract will identify an exact released file/table/vintage. No raw dataset was ingested. Primary-source pages, release archives and data landing pages were discovered via web retrieval on 2026-12-26; this is date-level discovery, not a guarantee every API query, historical vintage, exact timestamp or individual selector was validated. Typical lag is a planning estimate, not an observation release date. Coverage start/end remain blank deliberately until metadata is resolved.

The series catalog extends the header-only series contract with discovery and handoff fields for review. It contains **62 atomic proposals, 89 families, 9 derived specifications**; family names are planning keys only, not ingestible observation series IDs. Expand each family (e.g. different degree levels, corporate figures, product categories, tariff denominators, geographies, rates vs dollars) into atomic stable IDs, each with one unit, scale, period type, adjustment, price basis, and exact selector before acquisition. Mixed rows deliberately remain blocked. Status:
- alternate_id_title_checked (43): a named secondary metadata page or source series title was located (some rows have multiple named series). Title check is not assertion that each selector, frequency, exact unit, version, vintage, or archive is fully validated.
- specific_release_locator_checked (15): exact release section/table is known from this audit, not proof of automated retrieval or long historical coverage.
- table_selector_pending (102): publisher/table/field or family selector is proposed; do not execute until exact metadata and coverage are confirmed. This includes valid-looking but not verified codes.
- All rows are ingestion HOLD, rights reference-only pending review. None is approved by listing it. Page errors recorded in metadata_checks.csv are not evidence of missing underlying data; e.g. an import price alternate IR was located after EIUIR failed.
- The published-vintage source register must add exact release date/time, retrieval timestamp, archive locator, source status, and hash or immutable reference. Current mutable URLs are for discovery only. The as-of cutoff for final research is not guaranteed by these discovery checks; apply no-future-leakage tests before collecting any actual observations.

Suggested gate: accept this catalog as a reviewed work list with explicit unresolved selectors, not as a validated input set. FND-02 may implement fixtures after maintainer approval, but may not acquire or silently resolve real data. For each chapter, approve an exact atomic catalog fragment and source rights/vintage preflight before collection. Any concept that cannot be resolved is marked unavailable, not guessed. Maintainer may require primary metadata resolution of a narrower core first; no dependent work begins automatically.

## Key audit corrections
- Open Doors 2025/26 totals and the annual rolling enrollment/OPT counts are substantiated; non-OPT enrollment declined about 8.28%. New enrollment is not a count of border arrivals. IIE annual and Fall snapshot respondent institutions are separate universes. Precise master's/doctoral subgroup counts remain secondary-corroborated pending the primary workbook.
- Wage-weighted H-1B cap selection is a verified rule with occupation/geography wage levels, not observed individual chances or equivalent to seniority. Registrations and cap slots are different quantities; FY25 selection changes break comparison.
- Current FLAG PERM processing time observations differ by 30/90/180-day completion window. PWD queue month is neither a second measured duration nor directly additive. Existing six-month layoff requirement is notification and consideration, not a mandatory 6-month recruitment pause; two-year bar is proposed, not established as implemented. Full alleged employer roster/impact cannot be substantiated; withhold it.
- Challenger technology announcements are different from actual laid-off workers and from CES information industry jobs. Report matched monthly/YTD windows. Information payroll fell while national nonfarm jobs grew over the same October year-to-year period.
- Four firms' 2026 Jan–Sep global cash purchases of PP&E can be recreated from filed statements; calendarize Microsoft and exclude noncash lease additions. The $496.723bn arithmetic is not a domestic investment accounting measure and not wholly AI-related. No direct causal attribution to GDP or headcount.
- Claims about a national OPT peak, a 2028 STEM labor cliff, causes of demand reductions, or systemic entry-level filtering remain hypotheses/scenarios, not established evidence.

Audit dispositions: supported 4, supported_with_correction 14, partial 9, unverified 3, hypothesis 4, contradicted 1. “Supported” here means author's limited source spot-check, not permission to publish. Partial/unverified/hypothesis claims stay outside findings until justified; contradicted wording is excluded. Audit numeric values are limited spot checks, not continuous time-series collected for chapter reports. No third-party reports or copyrighted plots are redistributed.

## Comparability and publication priorities
Use calendar monthly/quarterly/YTD matched periods separately from federal FY, academic year and visa cap year; levels and rates, stock and flow, SAAR and NSA, domestic and consolidated corporate, nominal and real, price and total return are never interchangeable. Preserve 2019 and 2022 anchors, and 2010–19 context when coverage permits. Ratios must use aligned windows; no adding chain-dollar component levels. Record source releases available up to cutoff; a mutable historical series without a dated vintage is suitable only for an identified restatement, or unavailable for as-published. The archive and license status must be established per input.

High-value gap markers are listed even where there is no robust public national series: cohort transitions, occupational seniority, asking rent and CRE, data-center-specific electricity and water, foreign military/overseas spending, and market breadth/total returns. Do not hide these gaps by using an unrelated proxy without labeling its scope.

## Review checklist
- [ ] Maintainer/independent reviewer checks the catalog scope and series atomicization gate, exact release links, and inherited-claim dispositions.
- [ ] Confirm the conservative public-repo rights decision and unresolved repo license; review per-source rights before any raw download or publication.
- [ ] Approve, narrow, or request resolution of unresolved metadata and release-vintage gaps. No FND-02 start until this PR is accepted and explicit maintainer instruction.
- [ ] Keep all other tasks HOLD; no report or release produced here.

Validation commands and results: see [validation.txt](validation.txt).
