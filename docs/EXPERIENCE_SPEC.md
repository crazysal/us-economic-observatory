# Experience requirements — discovery baseline

This is the approved-direction brief for the experience. [UX-01](../web/worker-household/README.md) implements the first local vertical slice after maintainer approval; its specific scope and review tasks are recorded with the prototype. This brief governs later expansion, not a commitment to build every route.

## Organize by three complementary entry paths

- **Questions:** why GDP growth may not feel like prosperity; how job opportunities changed; what is happening to housing affordability; where investment shows up physically; how sustainable financing looks.
- **Perspectives:** worker/job seeker, student/early-career talent, household/renter/owner, business/capital owner, government/taxpayer, region and international economy. These are aggregate analytical lenses, not personalized predictions.
- **Domains:** twelve accepted research chapters, indicators, methods and original sources; browse directly by domain or indicator without reading all chapters.

All roads lead to the same evidence and stable identifiers. No duplicate editorial or numeric source of truth. The three paths must be independently navigable, with stable deep links: the open explorer is not merely an export tab for the current story. The [EXP-01 reconciliation](ECOSYSTEM_RECONCILIATION.md) records why the first prototype needs this additional capability.

## Discovery as the primary reader interaction

A small, self-contained economic investigation should answer one accessible question, show one clear comparison with its actual scope/time/qualification, and offer meaningful next routes (another perspective, time window, related measure, counterpoint or source). Quick next/previous or swipe-like navigation is an optional pattern with accessible keyboard/button alternatives and a clear stopping point; no infinite outrage/engagement feed. Avoid asking a reader to configure a research query before learning anything. Curated views and customized views share the [investigation recipe contract](SEMANTIC_EXPLORATION_CONTRACT.md); a changed selection is exploratory unless a reviewed claim applies to its exact scope. No personal or political profiling. The eventual ability to compose and share a public investigation is a product hypothesis, not an accounts/UGC requirement.

## Progressive depth

| Level | Reader intent | Expected experience |
|---|---|---|
| L0 · Orientation (~30s) | Where does the economy stand? | Small set of meaningful signals, current cutoff/status, central synthesis and entry questions. |
| L1 · Direct answer (~1–2 min) | What does this mean for my question? | Concise, qualified answer with a few pertinent values and access to supporting evidence. |
| L2 · Guided exploration (~5–10 min) | Why do these changes coexist? | Visual story joining a few relevant chapters, alternative or contrary evidence, explicit period/definition limits. |
| L3 · Independent exploration | Compare, filter, investigate | Discoverable indicators, supported baseline/geography/context comparisons, precise values and status, download a rights-reviewed extract. |
| L4 · Research | Verify or reproduce | Exact vintage, chapter/series/claim/source references, methodology, original publisher releases, audit and reproduction links. |

Reading times are design targets, not measured claims. Deep-link entry at any level; maintain cross-level navigation and a route back. Important limitations at the point of interpretation, not buried in L4.

## Candidate story map (not launch commitments)

| Question / story | Complementary domains | Relationship to investigate |
|---|---|---|
| GDP grows — why doesn't it feel like it? | CH-01, 03, 04, 06 | Output/productivity vs hours, pay, cost and distribution; include counterevidence from real disposable income. |
| Changing economics of finding a job | CH-02, 03, 07 | Intake/OPT lag, payrolls, hiring, announced cuts and global investment; different universes, no conversion estimates. |
| Physical footprint of investment | CH-07, 08, 09 | Fixed investment vs corporate PP&E, electricity, construction and capital-goods imports; no AI-only attribution. |
| Housing affordability | CH-02, 04, 05, 06, 10 | Costs, income, stock/vacancy, mortgage rates and regional differences. |
| Who finances the economy? | CH-04, 10, 11, 12 | Bank balance sheets, debt service, markets, external financing; avoid double-counting stocks. |

Each L1/L2 story answers one question in plain language, shows roughly 3–6 self-contained charts when helpful (not a quota), includes competing evidence, precise source/period and contextual links, and can be shared independently. Not every original chapter needs a standalone polished story at launch.

## Meaningful interactions

- Retain fixed 2019 (pre-pandemic) and 2022 (inflation/tightening transition) anchors, explaining why they were selected; they are editorial context, not universally preferred dates. Offer latest comparable year, rolling 3/5 years, full comparable history or event/custom dates only when reviewed endpoints and operations support them. Keep actual levels, units, endpoints and denominators visible; distinguish date range, observation window, data release date and research vintage.
- Let readers examine baseline sensitivity without stale conclusions; label each claim's applicable period, and offer approved alternatives or show that no approved interpretation for the selection exists. Never silently change or invent an interpretation. For HPI vs hourly pay, the relative cumulative growth differs from 2019 vs 2022; September vs November windows and incomplete affordability scope matter.
- Independent discovery starts from a concept or domain, then available measures, definitions and scope, compatible timeframe/geography/population options, related and contrary evidence, table/chart and source paths. Distinguish publishable, not reviewed, withheld/reference-only, absent and noncomparable states. Some chapter detail goes beyond the 152 integrated indicators; metadata coverage review is not numeric authorization. Offer a useful original-source link or explanation when no value can be shown.
- Compare only compatible series/regions; explicitly label nationally vs statewide vs metro/sector and different stock/flow/FY/AY windows. Do not splice coverage.
- Switch real/nominal, aggregate/per capita, or data context only where reviewed corresponding definitions exist; no guessed deflators or per-capita values.
- For later vintages, select as-published or restated. Keep current and historical versions distinct; show unavailable or incompatible comparisons instead of fabricated data.
- Provide a direct evidence drilldown, table alternative or accessible label, data download and cite/share reference. No user-selected interpolation, undocumented transformation or personal predictive advice.

Mobile-readable headings, axes, legends, direct links; keyboard access, contrast, focus and understandable control labels; no forced horizontal scrolling for core reading. Handle empty/no-rights/preliminary/not-comparable states explicitly. Avoid decorative UI, redundant copy and inaccessible visual-only data. See [publication contract](PUBLICATION_CONTRACT.md).

## Vertical slice first

UX-01/WEB-01 selected one high-value question using PUB-01 evidence (see [prototype PR #44](https://github.com/crazysal/us-economic-observatory/pull/44)). It demonstrated publication and selected exploration, not breadth/discoverability or completed usability testing. EXP-01 retains the prototype; ARCH-01 defines the semantic and temporal contract, with a bounded offline reference check. WEB-02 then tests reader-driven investigation; WEB-03 tests the same architecture on a distinct cross-domain question. Evaluate actual desktop/mobile and keyboard behavior, comprehension, unprompted discovery, understanding of period sensitivity, depth, trust, rights safety, maintainability and reasonable performance. Test with representative readers before broadening. Defer chart/library adoption until the two story types justify it. No new data or UI implementation is authorized by the spec alone.
