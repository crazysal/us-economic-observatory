# Research protocol

## Source priority
1. Original government/statistical datasets and direct official releases; public corporate filings for company measures.
2. Clearly documented research institute or industry datasets (e.g. IIE, Challenger, index providers) only for concepts their data actually measures.
3. Secondary reporting as triangulation or leads, not unsupported authority.

FND-01 inventories source families and proposed series; the maintainer accepted this as discovery, not ingestible metadata. Each chapter owns exact selector, unit/scale, coverage, release/vintage, rights and comparability resolution in a localized preflight; review that preflight before real collection. See [chapter bundle workflow](CHAPTER_PREFLIGHT.md).

## Methodological minimum
1. Define question, numerator, denominator, observation universe, frequency, geography, seasonality, and exact unit.
2. Establish point-in-time release availability as of the approved run cutoff (initially 2026-12-26); distinguish revised historical vintage, preliminary and later revisions. No future leakage. Never substitute a current revised series into an earlier as-published report. If the historical vintage is unavailable, record the gap; restatements are separate.
3. Extract source snapshot or reproducible source locator and hash where allowed. Save metadata; preserve raw values and missingness.
4. Reconcile totals and components, independently spot-check values, inspect series discontinuities and outliers. Explain rounding.
5. For transforms, use explicit denominators; no arbitrary population interpolation or mixing series. Transformations record script/version, parameters, parent observation IDs, and vintage.
6. Use valid comparisons (monthly levels matched month; quarterly SAAR labeled; annual sums of flows; end-period stocks; same YTD months). Real dollar base year; distinguish regular vs advance degrees, application vs approval, announced layoffs vs realized headcount. Separate weekly wage proxy from total compensation; cash CapEx from lease inclusive; Census net migration from visa issuance; rent indexes from asking rent. No double counting.
7. Record limitations and negative/contradictory results. Identify confounders, lag and alternatives. Correlations are not causal effect estimates.
8. Review each number and figure against source/claim ledger; do not cite a home page alone where a dated table or API series can be cited.

## Candidate sources by chapter (to be validated, not verified data)
BEA/BLS/FRED, Census/ACS/NCES/CDC/IIE/State/USCIS/DOL, New York Fed household credit, FHFA/BLS rent/Census housing/Freddie Mac; BLS price series; SEC EDGAR/BEA/Fed G.17/Census; EIA/FERC/LBNL/USGS; USITC/Census/BLS/Treasury; Fed/FDIC; Treasury/CBO/USAspending/ForeignAssistance.gov; BEA external accounts/TIC/index publishers/IMF/OECD. No source is approved solely by appearing here.

## Findings tiers
- Observed: direct measurement with cited series and date.
- Derived: calculated reproducibly from observed data.
- Preliminary: publisher-labeled or incomplete window.
- Hypothesis: interpretation tested against evidence.
- Scenario: conditional forward assumption, not observation.
- Unknown: no defensible value yet.
