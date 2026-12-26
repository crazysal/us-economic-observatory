# Project plan — US Economic Observatory (inaugural vintage v2026.12)

## Objective
Produce a recurring, evidence-led assessment of the United States, beginning with the December 2026 snapshot entering 2027, with vintage-locked datasets and reproducible PDFs, without political rhetoric, predetermined conclusions or investment recommendations. Research hypothesis (not finding): output, capital, jobs, demographics and household purchasing power may be diverging. Test alternatives.

## Status and gates
- G0: administrative bootstrap PR accepted; repository settings and work queue approved.
- G1: source/series inventory and data-validation framework independently reviewed. Only after explicit maintainer authorization may research begin.
- G2: each chapter evidence pack passes source, transformations, definition, consistency and claim review. Chapters may work in parallel after G1 if paths do not overlap.
- G3: integration and cross-dimensional tests pass; contradictory results reconciled; limitations recorded.
- G4: scenario analysis and PDF release candidate reproducibly build and pass audit.
No phase starts solely because an issue exists. Maintainer explicitly authorizes each wave; issues are backlog, not running jobs. Every subsequent release repeats the cutoff, validation, review and publication gates; reuse accepted infrastructure instead of duplicating it. The runbook specifies retrospective and revision comparisons.

**Midpoint checkpoint:** ADM-00, FND-01/02 and CH-01–05 accepted. ADM-01 ([#28](https://github.com/crazysal/us-economic-observatory/issues/28)) audits the accepted baseline and adds offline replay/export; CH-06 is held pending explicit instruction. The original task DAG and chapter order remain unchanged. See [midpoint review](docs/MIDPOINT_REVIEW.md) for integration priorities.

## Time, geography and analysis
- Focus: 2022–2026 rolling five-year trajectory; 2019 baseline and 2010–2019 comparator; 2000 onward where structurally relevant; conditional 2027–2030 scenarios.
- Compare same-month or same-quarter observations, full-year actuals and matched YTD where needed. Explicitly align federal fiscal, academic and visa seasons. Use cutoff 2026-12-26 Pacific.
- US national, state GSP and selected metros (especially CA/Bay Area; also TX, WA, NY, FL, AZ, NV); global benchmarks (China, India, Germany, Japan, Canada, UK, South Korea) only where comparable.
- Absolute levels, YoY, matched YTD/TTM, real vs nominal, per capita, ratios and index bases 2019 and 2022; confidence/revision labels. Not every transform fits every series.

## Work packages (one bounded PR per package)
| Wave | ID | Scope | Depends on |
|---|---|---|---|
| 0 | ADM-00 | Bootstrap, templates, standards, backlog only | — |
| 1 | FND-01 | Audit inherited claims; source/series inventory and definition decisions | ADM-00 |
| 1 | FND-02 | Build reusable ingestion/validation, run configuration, vintage-aware comparison framework and synthetic fixtures; pin environment | ADM-00; FND-01 |
| 2 | CH-01 | GDP/GDI, GSP, output decomposition, productivity and profits | FND-01/02 |
| 2 | CH-02 | Demography, domestic/international education, F-1/OPT/H-1B/PERM, migration and cohort timing | FND-01/02 |
| 2 | CH-03 | Employment, labor demand, layoffs, occupations, compensation and grad outcomes | FND-01/02 |
| 2 | CH-04 | Households, income, debt, savings, net worth and distribution | FND-01/02 |
| 2 | CH-05 | Housing, rent, mortgage affordability, inventory, vacancy and commercial real estate | FND-01/02 |
| 2 | CH-06 | Inflation, essential costs, wages and upstream price transmission | FND-01/02 |
| 2 | CH-07 | CapEx, industrial capacity, construction, companies and corporate economics | FND-01/02 |
| 2 | CH-08 | Energy, grid, utility rates, fuel, water and infrastructure | FND-01/02 |
| 2 | CH-09 | Critical materials, import/export by end use, customs duties, tariffs and supplier concentration | FND-01/02 |
| 2 | CH-10 | Rates, Fed balance sheet, bank performance, lending, delinquency, credit conditions | FND-01/02 |
| 2 | CH-11 | Fiscal accounts, debt, interest, foreign assistance, state/local standing | FND-01/02 |
| 2 | CH-12 | Equity/bond/commodity markets, external accounts, TIC/FDI and global comparisons | FND-01/02 |
| 3 | INT-01 | Consolidate indicators, cross-dimensional tests and national balance sheet | CH-01–12 |
| 3 | INT-02 | Conditional 2027–2030 scenarios, competing explanations, leading indicators | INT-01 |
| 4 | REL-01 | Build report, source register, dataset, figures, dashboard, and release candidate | INT-01/02 |
| 4 | REL-02 | Independent end-to-end audit; release only after maintainer approval | REL-01 |

## Chapter evidence packs
Each CH task owns research/<release_id>/CH-xx/ and distinct validated data/figure outputs. Shared methodology stays versioned separately. Submit README (question, scope and sources), method, observation file(s)/manifest, source register entries, transformations, claim ledger, chapter draft, figure manifest and validation report. If a package becomes too large, propose subdivision as child issues before work; no mega-PRs. Separate source data and commentary in diffs. Review by a different reviewer or maintainer.

## Integration investigations
Capital vs labor, output vs household prosperity, population vs housing, mortgage affordability, talent cohorts vs job demand, power/grid vs CapEx, materials/trade dependence, tariff pass-through, credit quality and bank performance, fiscal servicing vs GDP and tax capacity, asset prices vs profits/earnings, and regional redistribution. Use time lags and confounders; descriptive results are not causal proof.

At INT-01, reconcile publisher selectors, definition versions, geography IDs, overlapping values and source vintages before constructing the canonical master panel. Keep chapter-qualified input keys and retain unresolved differences; map chart/table-only derived indicators to repeatable transforms with lineage before exposing them in the master dashboard. See the midpoint review.

## Release package
- Comprehensive PDF, executive summary, chapters, methodology, limitations, references.
- Machine-readable observations and sources, master rolling tables, derived indicators, charts, dashboard.
- Reproducible build instructions, environment/version lock, validation/claim audit, release manifest with checksums.
- No single point forecast or invented probabilities. Conditional scenarios distinguish assumptions, evidence and falsifiers.
- On subsequent cycles, previous-vintage comparisons include same-definition period change, revisions to historical periods, coverage changes, methodology changes, and scenario follow-up, without silently overwriting original results. Read [recurring runbook](docs/OBSERVATORY_RUNBOOK.md).

## Decision log at bootstrap
- Repository is public per maintainer choice; no private context.
- No specific data redistribution license chosen yet; review source rights and repository license before release.
- No external research tasks are launched; all backlog tasks remain held until authorization.
