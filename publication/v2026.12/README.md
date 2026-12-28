# PUB-01 — first-slice evidence review

Review date 2026-12-28; frozen evidence v2026.12, cutoff 2026-12-26 23:59:59 Pacific. Scope [#40](https://github.com/crazysal/us-economic-observatory/issues/40), 14 candidate measures for the worker/household experience. Source research remains [INT-01](../../research/v2026.12/INT-01/README.md) and its [metric history](../../data/processed/v2026.12/INT-01/metric_history.csv). This is an exposure decision, not a new research vintage, full-repository clearance, a license, or deployment.

## Result

| Disposition | 2019–2026 fixed-anchor rows | Meaning |
|---|---:|---|
| allow | 42 | 34 exact original-publisher levels and 8 recomputed real-hourly-pay proxy rows |
| blocked | 53 | Mirror matches, but exact direct primary publisher levels not independently verified |
| reference_only | 16 | PMMS rates and payment derivation; no numeric exposure |
| unavailable | 1 | 2026 full-calendar-year median income not available at cutoff |
| Total | 112 | 14 measures × 8 years |

Fully eligible: November average hourly earnings, all-items CPI-U, CPI-adjusted hourly earnings proxy, grocery CPI; September purchase-only FHFA HPI. Partial: calendar 2024–2025 real median household income (2025 latest, no fixed-anchor comparisons). For allowed levels, 101 comparison fields passed checks; 176 are withheld because a required level is ineligible, 59 structurally unavailable. These counts refer to three existing comparison fields per row, not distinct additional indicators.

The working vertical slice can answer **“Why can rising pay still feel like less purchasing power?”** using wages, inflation, grocery prices, house prices and the income counterpoint; it cannot yet make an approved GDP/productivity-vs-pay headline. Do not promote the broader question without unblocking its evidence. UX-01 chooses the final journey; no UX, framework or data-serving code is specified here.

## Review artifacts

- [Row allowlist](first-slice-review.csv): stable metric/year keys, actual periods, frozen status, lineage, direct check and disposition, separate comparison gates. No duplicate numeric store. The audit ledger is a build input, not a public download.
- [Source/rights review](source-review.csv): original agency entry point, exact table/date locator, definition, rights policy, check coverage and limits; historical FRED code retained to reconcile research. Source review does not override a blocked row or clear all series from an agency.
- [Claim review](claims.csv): deliberately narrowed to the supported **parts** of broader research claims; a reference to a research claim is not clearance of its other assertions. Field refs use `metric_id:year:field`. Claims with any withheld requirement remain blocked. No numeric claims outside this ledger in the first slice.
- [Publication contract](../../docs/PUBLICATION_CONTRACT.md): versioned adapter fields, gates and separation of editorial content, evidence and presentation.

## How checks were done

- Reconcile the accepted integration metric history with qualified source and observation lineage from the offline integrated master. All 87 available direct-series anchors matched dated FRED mirror table levels (after the specified GDP scale conversion). This verifies the stored transcription, not independent agency provenance. Mirror display/release dates are those accepted in the frozen pack, no claim of a new archival capture.
- Original agency exact checks: BLS [CES](https://data.bls.gov/timeseries/CES0500000003), [CPI-U](https://data.bls.gov/timeseries/CUSR0000SA0), [food-at-home CPI](https://data.bls.gov/timeseries/CUSR0000SAF11) November columns 2019–2026; [FHFA Q3 2026 report](https://www.fhfa.gov/document/d/hpi/fhfa-house-price-index-report-2026q3#page=40) September rows 2019–2026; Census [2025 income release](https://www.census.gov/newsroom/press-releases/2026/income-poverty-health-insurance-coverage.html) 2024–2025. BLS [December 4 CES](https://www.bls.gov/news.release/archives/empsit_12042026.htm), [December 10 CPI](https://www.bls.gov/news.release/archives/cpi_12102026.htm) and [real earnings](https://www.bls.gov/news.release/archives/realer_12102026.htm) corroborate latest vintages; BLS tables keep latest preliminary pay. Census original release Sep 15, mirror Sep 16; preserve accepted provenance. Historical income file H-5 not independently retrieved. The BLS productivity release corroborates rounded Q3 2026 indexes, not exact 2019–2026 levels. BEA releases establish definitions and timing, not all exact historical levels; direct rent series not recovered. No correction to accepted inputs and no inference from absent values.
- Recomputed all eight real AHE values from original-publisher-matched AHE/CPI, verified each eligible percent comparison against both source-backed anchors (including 2019/2022 and prior year); verified period selection, status, qualified source/observation refs and expected shares of eligible/blocked data. Rounded publisher figures can differ from unrounded derived calculations. Never substitute a different deflator, estimate, or month.
- Claim review: growth in real household income is a counterexample to a blanket decline narrative; annual household income cannot be directly compared as the same population or month as the payroll hourly average. House-price levels are not purchase costs and a price index cannot measure affordability without income, financing and geography. HPI September and wage November windows labeled separately. National measures do not explain a particular individual's experience.

## Rights and launch boundary

Original federal data reuse with attribution is supported by [BLS](https://www.bls.gov/opub/copyright-information.htm), [BEA](https://www.bea.gov/help/faq/145), [Census](https://www.census.gov/about/policies/citation.html) and [FHFA HPI policy/FAQ](https://www.fhfa.gov/faqs/hpi). This is limited to the agencies' own statistics, not logos, protected third-party content, original report artwork, or endorsement. [FRED service terms](https://fred.stlouisfed.org/legal/terms/) separately restrict scraping, content/service reuse and some software uses. Use only independently verified original-agency data for the adapter; preserve FRED attribution as historic research provenance, do not use the FRED service as a product data source, redistribute FRED assets, or mirror the service. The accepted pack itself is not relicensed by this review. Freddie Mac series remain reference-only under the existing research decision; no additional redistribution rights assumed. The final repository/code/documentation license remains a maintainer decision before launch.

The M0 gate is reviewable because every candidate has a disposition and a usable eligible subset exists. Blocked measures can be resolved as targeted publisher-level reviews if needed for UX-01/M1, without reopening all research. Public deployment still requires the M2 full material-claim, rights, lineage, accessibility and build review and explicit authorization. No public site or release artifact was created.

**UX-01 editorial correction (2026-12-28):** Building the baseline switch exposed an overgeneralization in `worker_home_prices`. HPI grew faster than nominal pay from 2019, but slightly slower from 2022 (separate matched September/November windows). The corrected claim preserves its allowed fields, reviewed data and source rights; only the interpretation changed.
