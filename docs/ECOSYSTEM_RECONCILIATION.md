# EXP-01 — Ecosystem and evidence-coverage reconciliation

Discovery checkpoint · M1 · 2026-12-28 · [issue #45](https://github.com/crazysal/us-economic-observatory/issues/45) · evidence vintage v2026.12. This records why the direction changed after the first prototype and what to reuse, not a new economic release, rights determination, stack selection or implementation authorization. The [charter](PRODUCT_CHARTER.md), [experience spec](EXPERIENCE_SPEC.md), [publication contract](PUBLICATION_CONTRACT.md) and [roadmap](PRODUCT_ROADMAP.md) remain authoritative for their respective requirements.

## 1. Product evolution and decision

The original question was where the US economy stands entering 2027, looking past political rhetoric at enrollment and immigration pipelines, output, labor, payrolls, layoffs, investment, housing, costs, resources, trade, fiscal and financial conditions. Phase I answered it in twelve chapters and an integrated, frozen assessment. Phase II changes the consumption model, not the accepted research.

- A 60-page PDF is useful as a portable archive but not necessarily how a general reader will investigate an economic question. A concise briefing, data and charts are secondary distribution products of the same evidence. Speculative scenarios are optional; recurring observations and retrospective evaluation are more defensible.
- The public repo is the research and provenance backbone, and should be useful independently; the interactive experience is the public-facing product. No claim of adoption or unique invention. The core product hypothesis is that an explanation of **why different people experience the same economy differently** can be more useful than another aggregate dashboard.
- [PUB-01](../publication/v2026.12/README.md) established a default-deny numeric publication boundary. [UX-01/WEB-01 (#44)](https://github.com/crazysal/us-economic-observatory/pull/44) demonstrates one local wage/purchasing-power story, with a 2019/2022 switch, a few charts, six indicators, precise source paths and exports. It does not establish independent discovery, test all accepted research, or prove reader comprehension. The maintainer found the MVP a viable starting point, but asked why the periods, indicators and conclusions were chosen, and why independent navigation leads only to the author's preselected chart/CSV options.
- This is a meaningful prototype result: the author-selected story and first-slice publication subset constrain discoverability. More charts or a different visual theme alone won't solve it. Treat **semantic exploration** (available concepts, definitions, dimensions, coverage, comparison compatibility, evidence relationships, and exposure status) as a missing product capability. Do not confuse a source directory, research catalog, integrated scorecard, approved public dataset and story.
- Three independent entry paths must coexist: questions, aggregate perspectives (worker, new entrant, renter/owner, business/capital owner, taxpayer, geography), and open domain/indicator exploration. Same evidence and IDs; readers can move sideways as well as deeper. No individual predictions, personal budget inference, or political ratings.

The hypothesis is the *combination* of cross-domain economic divergences, disaggregated perspectives, transparent baseline/definition choices, contrary evidence and recurring frozen vintages. Other projects already implement many of these individually. Validate usefulness with real readers, not chart count, stars or claims of novelty.

## 2. Internal reconnaissance

Facts below are inventory counts, not evidence quality metrics or rights clearance. Derived directly from existing tracked files: [integration manifest](../research/v2026.12/INT-01/integration_manifest.json), [metric definitions](../research/v2026.12/INT-01/metrics.csv), [metric history](../data/processed/v2026.12/INT-01/metric_history.csv), [series map](../research/v2026.12/INT-01/series_map.csv) and [first-slice review ledger](../publication/v2026.12/first-slice-review.csv). No new numeric store.

| Layer | V2026.12 inventory | Role / caveat |
|---|---:|---|
| Discovery phase | 82 source entries; 160 candidate series | [source catalog](../config/source_catalog.csv), [series catalog](../config/series_catalog.csv) are prior preflight discovery (all 160 HOLD in that historical catalog), not actual acquired data or authorization to rerun. Chapter-specific registers resolved it. |
| Chapter inputs | 1,210 qualified definitions; 57,249 observation/lineage rows; 2,910 qualified source rows | Chapter series and source IDs, varied frequency/coverage. Source rows are not distinct publishers. |
| Canonical research | 1,134 definitions; 49,251 canonical observations | Locally regenerated master and origin links; some reference-only or unavailable; not a public bundle. |
| Selected analytical history | 152 metrics across 16 domains; 1,216 year slots (2019–26); 1,000 populated, 216 unavailable | Not the entire time series library. Populated includes 725 observed, 195 derived, 80 preliminary; not necessarily publication eligible. |
| Relationships | 14 comparisons; 13 balance sheet rows; 12 hypotheses; 121 chart artifacts | Existing semantic seeds, not proof of causal links. |
| PUB-01 | 14 selected metrics × 8 years = 112 rows; 42 allow, 53 blocked, 16 reference-only, 1 unavailable | Remaining 1,104 metric-year slots / 138 integrated metrics **not reviewed in PUB-01**; not explicitly blocked or cleared. 101 allowed comparison fields on eligible rows; no blanket source approval. |
| UX-01 | Six fully or partly eligible metrics | Nominal pay, headline CPI, real-pay proxy, food at home, home prices, 2024–25 real median household income. No other metric's numbers should enter that bundle. |

The [integrated scorecard](../research/v2026.12/INT-01/scorecard.md) is the useful 152-metric launch discovery inventory, not a ceiling on the research. Examples of actual longer series definitions: CH-01:gdp_real quarterly start 2000; CH-03:CES0500000003 monthly start 2010; CH-05:HPIPONM226S monthly start 2010; CH-04:MEHOINUSA672N annual start 2010. See the corresponding chapter `series.csv` for exact definitions; start/end bounds do not guarantee uninterrupted observations or rights. Chapter data include point estimates and projected/scenario horizons (CH-08/11/12); never turn a series end-date into a latest actual. No historical extension by interpolation.

### Integrated inventory by domain

Metric counts are from `metrics.csv`; populated slots from nonempty `value` in `metric_history.csv`; reviewed and numeric-allowed counts from `first-slice-review.csv` joined by metric ID/year. Each metric has eight selected slots. This snapshot is audit context for ARCH-01, not a second live catalog.

| Domain | Metrics | Populated slots | Reviewed slots | Allowed slots |
|---|---:|---:|---:|---:|
| Capital | 10 | 74 | 0 | 0 |
| Credit | 10 | 77 | 0 | 0 |
| External | 10 | 66 | 0 | 0 |
| Fiscal | 11 | 82 | 0 | 0 |
| Global | 4 | 16 | 0 | 0 |
| Households | 14 | 111 | 32 | 18 |
| Housing | 9 | 72 | 32 | 8 |
| Labor | 13 | 84 | 0 | 0 |
| Markets | 6 | 34 | 0 | 0 |
| Output | 9 | 72 | 32 | 0 |
| Population | 5 | 29 | 0 | 0 |
| Prices | 6 | 48 | 16 | 16 |
| Regions | 7 | 56 | 0 | 0 |
| Resources | 9 | 35 | 0 | 0 |
| Talent | 18 | 74 | 0 | 0 |
| Trade | 11 | 70 | 0 | 0 |
| **Total** | **152** | **1,000** | **112** | **42** |

### Coverage and gaps

[Catalog crosswalk](exp-01/catalog-crosswalk.csv) maps all twenty categories from the external reference below, plus three Observatory-specific themes, to chapter IDs and representative existing integrated metric IDs, the limitation and a disposition. Qualitative coverage is concept-level, not a claim of full equivalent series coverage. [Candidate sources](exp-01/candidate-sources.csv) identifies a small set of high-value source/series families and targeted checks. Neither is an ingestion queue; no dataset, license or availability was validated just by finding the source page.

| Question / gap | Existing evidence | First move |
|---|---|---|
| Why are wages not experienced equally? | CH-03 average earnings/ECI, industry and selected county QCEW; CH-04 median personal/family/household income | Promote reviewed definitions and investigate matched individual wage progress / new-hire offers as distinct measures, not substitute wage series. |
| How does inflation vary by household resources? | CH-06 CPI/PCE/category prices and annual CE mean budget; CH-04 2025 CE income-quintile income and total spending | Expose existing CE comparison after review, extend longitudinal quintile/basket detail and evaluate official research CPI by quintile. CE means are not matched household budgets. |
| How do owners and renters experience wealth and costs? | CH-04 SCF homeowner/renter median wealth and DFA top/bottom shares; CH-05 ACS rent/owner costs, occupied rent, Zillow asking-rent snapshot, mortgage and construction | Review and make these distinctions discoverable; extend geography/tenure/historical coverage deliberately. Asking vs occupied rents are different populations; Zillow redistribution not presumed. |
| How is income connected to aggregate growth? | CH-01 GDP/GDI/productivity, CH-04 DPI/median incomes and wealth | Direct review of GDP/productivity/DPI blocked in PUB-01; assess BEA household distribution of NIPA income for gaps. |
| Is labor demand shifting ahead of payrolls? | CH-02 enrollment/OPT/H-1B/PERM, CH-03 JOLTS/payrolls/announced cuts/graduate unemployment | Preserve different universes; consider advertised wage and job posting signals, higher-frequency activity only for a defined question. No cohort conversion or tech occupation from Information sector alone. |
| Where does investment show up? | CH-07 issuer PP&E/cash flow and national fixed investment; CH-08 power, fuels; CH-09 capital goods/mineral dependencies | Strong second vertical slice after appropriate review: investment, jobs, physical constraints, trade; no AI-only attribution. |
| How different is the local economy? | CH-03 selected counties/metropolitan payrolls, CH-05 local HPI and asking rent, CH-08 CA/TX electricity, CH-12 state GDP/comparators | Expand only where meaningful, with ACS margins of error, boundaries and common periods. National and local aggregates do not imply a reader's circumstances. |
| What's missing outside measured market activity? | No dedicated unpaid-work/civic-life analysis identified; limited freight/logistics, alternative trackers and high-frequency spending in current packs | Consider ATUS when explaining household exposure; defer broad alternative data accumulation, procurement/political disclosure and speculative market risk models unless a scoped question justifies them. |

## 3. External survey — reference, learn, evaluate, or defer

Reviewed public repository descriptions, documentation and linked primary publisher entry points during the Dec 28 discovery pass. No external code executed, dependency installed, data downloaded, fork created, or complete license, functionality or source-recency audit performed. External projects evolve independently; links and descriptions describe the observed documentation, not blanket endorsements. Do not import a catalog into the research manifests.

| Benchmark | What already exists | Reuse decision |
|---|---|---|
| [JovaniPink/awesome-economic-data](https://github.com/JovaniPink/awesome-economic-data) | High-frequency and alternative U.S. series, method notes, [machine-readable index](https://github.com/JovaniPink/awesome-economic-data/blob/main/catalog/resources.v1.json), [index contract](https://github.com/JovaniPink/awesome-economic-data/blob/main/docs/knowledge-resource-index.md). Distinguishes advertised vs received pay, access and source authority; index includes unknowns. | **Reference and selectively map.** Schema patterns for ID, original locator, coverage, review/access status, exclusions. Link stable external IDs when reviewed, don't copy entries or assume current availability, license, source reliability. |
| [awelist/awesome-economics](https://github.com/awelist/awesome-economics), [antontarasenko/awesome-economics](https://github.com/antontarasenko/awesome-economics) | Broad economics APIs, data, tools, literature and computational methods. | Reference directories, not competing observation stores. |
| [wilsonfreitas/awesome-quant](https://github.com/wilsonfreitas/awesome-quant) | Financial/time-series, quantitative analysis, portfolio/backtest tooling. | Reference for financial sources only, not an investment product. |
| [hanlulong/awesome-ai-for-economists](https://github.com/hanlulong/awesome-ai-for-economists), [meleantonio/awesome-econ-ai-stuff](https://github.com/meleantonio/awesome-econ-ai-stuff) | Economic-data MCP/server discovery, AI/research workflows and agent skills for analysis. | **Evaluate selectively in later authorized research**, not production dependencies. Inspect maintainer/permissions, terms, pin revisions, validate exact queries, compare original release files, no arbitrary skill execution or automatic ingestion. |
| [Economics Observatory](https://www.economicsobservatory.com/), [ECOvisualisations](https://github.com/EconomicsObservatory/ECOvisualisations) | Question-led explanations; article-linked chart specs and data, metadata, share/embedding patterns. | Learn from separation of story, series, spec, rendering and exports. Candidate for reuse of patterns; no fork/library chosen, source datasets may have separate licenses. |
| [Our World in Data](https://ourworldindata.org/), [reuse/embedding guide](https://ourworldindata.org/faqs) | Narrative + interactive charts, tabular data/metadata export, configurable selections, archived vs live embeds. | UX benchmark: independent chart control, stable/shareable state, source and scope; avoid importing full publishing stack. |
| [USAFacts](https://usafacts.org/our-data/) | Accessible government-data explainers and yearly economy snapshots. | Audience, plain-language and nonpartisan reference; no claim this problem space is unoccupied. |
| [Opportunity Insights Economic Tracker](https://opportunityinsights.org/tracker-resources/) | Anonymized private data — spending, jobs, postings by geography/industry/income. | Benchmark disaggregation, visual comparisons, methods. Candidate data requires coverage/cadence/rights and sample-bias review; not a live dependency. |
| [Data Commons](https://datacommons.org/), [observation API](https://docs.datacommons.org/api/rest/v2/observation.html) | Entity/variable/date observations with source facets and availability discovery. | Learn semantic modeling, source-selectable geography/variables; link-out/discovery possible. Never silently blend incompatible facets. |
| [enesbol/Economic-Tracker-Streamlit-Dashboard](https://github.com/enesbol/Economic-Tracker-Streamlit-Dashboard) | Community dashboard inspired by Opportunity Insights. | Supplemental architecture reference; primary OI methods are authoritative, not the demo. |
| [moshesham/Economic-Dashboard](https://github.com/moshesham/Economic-Dashboard) | Streamlit-oriented data modules and offline modes. | Analyst-tool benchmark; our replay and offline prototype already address a similar need. No stack switch based on README. |
| [Vega-Lite](https://vega.github.io/vega-lite/) | Declarative JSON grammar for charts, selections and reusable visualization design. | Evaluate once two different stories establish rendering requirements; compare accessibility, mobile, share state, offline size and exact labels. No mandatory dependency. |
| [ALFRED](https://alfred.stlouisfed.org/help) | Point-in-time revisions for past economic data releases. | Vintage-awareness benchmark. Preserve Observatory as-published and restated matrices separately; no data copying without review. |

**Source rights are not code rights.** FRED's [legal terms](https://fred.stlouisfed.org/legal/) and [2024 terms update](https://fred.stlouisfed.org/news/2024/06/weve-updated-our-terms-of-use-action-requested) explicitly restrict specified software/AI-related uses and third-party data uses; an API or MCP connector does not bypass this. Prefer original agency files (BLS, BEA, Census, EIA, etc.) and independently reconciled approved snapshots. Do not build an FRED-driven AI/software ingestion service on the assumption that the data are freely reusable. See PUB-01 for evidence-specific disposition. External license review and test retrieval belong to each scoped task.

### What to own versus not own

Own: question/relationship model, comparison eligibility and period rationale, balanced interpretation, publication filtering, stable evidence IDs, shareable views and recurring vintage comparison. Extend existing source/series contracts, integrated mappings, replay and publication adapter.

Reuse/borrow: source discovery directories, vetted connectors/skills when authorized, chart-spec and rendering patterns, standard data formats, independent exploration patterns. Prefer linking a capable primary resource over reproducing it.

Avoid or defer: general-purpose data portal, real-time market/news tracker, replacing research with a universal AI agent/chatbot, personalized conclusions, unnecessary graph database/vector database/microservices, dashboards with every accepted figure, wholesale catalog import and heavy dependencies before a need is demonstrated.

## 4. Architecture implications for ARCH-01 (not its implementation)

Conceptual flow, not five services:

1. **Discovery**: link catalog resources and original publishers; known coverage, source authority, rights and tested retrieval remain distinct facts. Existing `config/source_catalog.csv`, chapter preflights and EXP-01 crosswalk are the inputs.
2. **Evidence**: chapter-owned source/series/observation/transform/claim registers, INT-01 canonical map and derived measures. Preserve definition/version, geography and universe, units and denominator, actual observation period and release/cutoff, preliminary/scenario/unavailable state, source refs.
3. **Semantic exploration**: explicit searchable concepts/aliases and measure IDs, dimensions (population, place, sector, frequency, price/seasonal basis, vintage), available coverage, related measures and counterevidence, allowed comparisons. Use existing `metrics.csv`, `series_map.csv`, `relationships.csv`, claims and chapter definitions before designing new metadata. Distinguish related measures from equivalent definitions, contextual/contrary evidence from causal links. Start with static generated metadata, not a database. Exact query/response/transform schema, search and graph relationships are ARCH-01 design work; do not create parallel manually maintained economics.
4. **Publication and product**: default-deny adapter supplies only allowed numeric observations, approved comparisons/claims, and safe metadata. Discovery of a measure does not authorize its values. Independent navigation and guided stories consume the same approved interface. Metadata-only entries disclose appropriate known availability/review status without shipping restricted payloads, refs or derived values. Include safe original-source links; no query can reconstruct withheld data.
5. **Distribution**: accessible mobile/desktop experience, direct links to a selected question/measure/period/vintage, chart and table exports, optional print or concise PDF; stable archive and later data/API consumers. No launch/deploy authorization.

Time design: retain 2019 (pre-pandemic) and 2022 (inflation and monetary-tightening transition) as useful reproducible editorial anchors, not normative years. Explain selection next to evidence. Latest year, rolling 3/5 years, full comparable coverage, event or custom periods are proposed alternatives only where exact reviewed endpoints and approved transforms support them. Show actual dates, frequency, seasonal adjustment, period vs publication/capture date and units. Fixed anchors may be appropriate for a study but an answer sensitive to date choice needs to disclose that sensitivity.

The prototype provides a real example: FHFA purchase-only HPI vs average hourly earnings shows different relative growth from 2019 vs 2022; the windows end in September and November respectively. This is not a mortgage payment or housing affordability ratio. The specific allowed endpoints and changed wording are in [PR #44](https://github.com/crazysal/us-economic-observatory/pull/44), the [review ledger](../publication/v2026.12/first-slice-review.csv) and integrated history; don't duplicate those numbers here. A different time choice must not leave a stale conclusion on screen; show editorial claim scope or compatible reviewed alternatives, not automatically invent a new economic narrative. Missing endpoint, noncomparable period and rights withholding are different states. No guessed data/deflators, client-side unreviewed economic transforms, interpolation or mixed vintage splice.

## 5. Next work and fresh-agent handoff

- Scope this review separately from the prototype review: UX-01 (#44) and M0 checkpoint (#43) remain separate PRs, not implicitly merged or promoted. Current status lives on GitHub.
- ARCH-01 after EXP-01 acceptance: design the minimum semantic contract, mapping and exposure gate for existing measures, deeper coverage and compatible selections. Prototype evidence relationships (question, related concepts, valid dimensions, permitted endpoints, counterpoint/limitations); avoid duplicating 152 metric definitions or committing the full master as a product asset.
- WEB-02 after approved contract and sufficient publication-safe data: one independent explorer, time rationale and supported comparisons (including explicit unavailable/unreviewed/withheld states), usable without starting a story. Demonstrate a direct link/share, table/source and safe exports. Don't expose lots of numbers merely to populate screens. Targeted publication-review work may be scoped if it blocks the reader tasks; this PR does not change any disposition.
- WEB-03: another cross-domain story (investment vs employment/physical demand is a candidate) using the same interface, subject to clearance. Validate the schema and chart renderer on different domains/period bases before expansion. Keep competing evidence and no causal assertions. No second full research collection.
- M1 reader test: a non-expert gets a direct answer; self-directed reader finds an indicator outside the authored slice; auditor changes a supported period, identifies why the story changes or remains qualified, sees differing periods and checks exact origin; researcher distinguishes missing vs unreviewed vs withheld and exports only approved evidence; maintainer builds both stories from one evidence layer. Actual rendered mobile/desktop, keyboard and reader checks remain necessary. Measure task completion and confusion, not vanity metrics. M2/M3 publication, archival and recurring run remain gated.

Start a new conversation by giving the repo URL and current authorized issue. Read `AGENTS.md`, `PLAN.md`, roadmap and issue from current dev; then this document, crosswalk, affected contract and applicable prototype PR. No prior chat is required to reconstruct the direction. Review notes are durable; current statuses belong to issue/PR, not a second tracker. See [roadmap](PRODUCT_ROADMAP.md) for scope boundaries.

### Reconciliation limits and repeatability

This is a category-level survey with selected source-level candidates, not a complete comparison against every upstream catalog entry or measurement-level gap audit, nor an independent fact/licensing audit. A `not_located` candidate means no matching series was identified in the relevant accepted chapter definitions during this pass, not proof that no such dataset exists. External methods, coverage and redistribution must be checked in a localized preflight before any acquisition. Use the current primary docs, not the earlier conversation.

To rederive the domain inventory locally (standard library; no network):
```python
import csv
from collections import Counter
from pathlib import Path
def rows(p):
    with Path(p).open() as f:
        return list(csv.DictReader(f))
m = rows("research/v2026.12/INT-01/metrics.csv")
h = rows("data/processed/v2026.12/INT-01/metric_history.csv")
r = rows("publication/v2026.12/first-slice-review.csv")
domain = {x["metric_id"]: x["domain"] for x in m}
for d in sorted(set(domain.values())):
    ids = {k for k, v in domain.items() if v == d}
    hr = [x for x in h if x["metric_id"] in ids]
    rr = [x for x in r if x["metric_id"] in ids]
    print(d, len(ids), sum(bool(x["value"]) for x in hr), len(rr),
          sum(x["disposition"] == "allow" for x in rr))
print(Counter(x["status"] for x in h))
print(Counter(x["disposition"] for x in r))
```
