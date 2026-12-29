# ARCH-01 — Semantic exploration and investigation contract v1

M1 · [issue #47](https://github.com/crazysal/us-economic-observatory/issues/47). Approved scope: architecture and offline conformance examples. This contract extends the [publication contract](PUBLICATION_CONTRACT.md) without changing first-slice schema v1, frozen evidence, rights decisions or the frontend. [EXP-01](ECOSYSTEM_RECONCILIATION.md) records motivation and external benchmarks; the [charter](PRODUCT_CHARTER.md) owns the long-term product vision. Future capabilities below are not implementation or release authorization.

## 1. Design decisions

The product is an economic intuition/discovery experience for ordinary readers, not an enterprise economist's data terminal. The same economy can be experienced differently by a wage earner, new graduate, homeowner, renter, entrepreneur or capital owner. Lenses are aggregate exposures, not diagnoses, invented budgets, political identities or inferred views. Prefer one compelling cross-domain question, a compact evidence-backed comparison and a meaningful next question. A reader can move between perspectives, inspect contrary evidence, or change the window without learning a series code. An advanced reader can inspect methods, recombine reviewed measures and share the exact investigation.

**One investigation model, several presentations.** A curated story, a reader's adjusted view and a future public post all reference one recipe: selected measures, evidence vintage, periods, transformations, alignment, scoped claims, limitations and citations. Content and presentation reference evidence; neither owns economic values. User-created results remain exploratory, not Observatory-endorsed claims. Borrow the curiosity of [Vigen](https://www.tylervigen.com/about-spurious-correlations) and the intuitive longitudinal graphics of [Gapminder](https://www.gapminder.org/teaching/materials/), not correlation dredging, opaque ranking or an engagement feed.

**Thin static first.** Existing standard-library build and static preview suffice at current scale. These are logical boundaries, not services: catalog/locators → frozen evidence + integrated definitions → semantic discovery + guarded query/analysis → presentation/exports. Keep numerical derivations in an auditable reviewed analysis module or build artifact; frontend chooses recipes and renders results. Future dynamic implementations may execute a verified portable operator over already cleared inputs, but never calculate unsupported economics or ship hidden values. WEB-02A extends this contract with the approved [software architecture](SOFTWARE_ARCHITECTURE.md): static-deployable React/TypeScript/Vite, reviewed evidence projection, async provider and reusable chart renderer. Evaluate backend/database only when a later slice proves a requirement. Do not replace FRED, Data Commons, the external catalogs, statistical packages or agent/MCP infrastructure.

## 2. Information model and repository mapping

| Object / identity | Required meaning | Current authority / v1 decision |
|---|---|---|
| Concept | Stable slug, plain-language label/aliases, optional parent, related concepts; e.g. pay, hiring, cost, wealth | Start with existing domain + metric IDs and explicitly reviewed aliases. No second series catalog and no required ontology database. |
| Entity / dimensions | Typed geography, issuer/organization, industry, population/tenure/cohort, universe and scope; each has namespace and source definition | Chapter `series.csv`, source definitions, INT-01 geography map. Missing dimension is unknown/not applicable, not US or all. Geography code and entity type are not interchangeable; preserve vintage boundaries. |
| Measure / series | `metric_id` + definition version, unit/scale/denominator, period basis, frequency, stock/flow/rate/index kind, seasonal/price basis, aggregation rule, dimensions, qualified input/series refs | [metrics.csv](../research/v2026.12/INT-01/metrics.csv), [series_map.csv](../research/v2026.12/INT-01/series_map.csv), [definition conflicts](../research/v2026.12/INT-01/definition_conflicts.csv), chapter series. Native series use canonical ID + definition version; integrated metrics are selected/derived views, not full native series. Never join by label. |
| Observation | Release ID, measure definition, actual start/end, period kind, value or missing, status/parents, source, lineage, publication disposition | [Selected history](../data/processed/v2026.12/INT-01/metric_history.csv), canonical master regenerated offline, original chapter observations. v1 integrated alias `metric_id:year` identifies a selected observation **inside one release**; do not mistake it for a CY total. |
| Event | Stable event ID, type/stage, date or interval, geographic/entity scope and source; approximate/uncertain date explicitly labeled | Reserved extension only. Announcement, acquisition closing, construction and operation are separate events; a single event is not a time series. Do not manufacture an event from a news headline. |
| Relationship | Typed edge from concept, measure or investigation to another; scope, evidence refs if factual, rationale and limitations | [relationships.csv](../research/v2026.12/INT-01/relationships.csv), [hypotheses](../research/v2026.12/INT-01/hypotheses.csv) and editorial choices. Types: related/context, complement, counterpoint, descriptive comparison, hypothesis/possible mechanism. Semantic equivalence is separately validated in series map; related does not mean equivalent, correlated or causal. A proposed link can be metadata only. |
| Claim | Versioned reviewed statement with exact dependent fields, applicability (definitions/periods/vintage), qualification and contrary context | [claims ledger](../publication/v2026.12/claims.csv); selector changes must suppress or visibly retain original scope of a no-longer-applicable claim. No on-the-fly assertion generation. |
| Investigation | Versioned recipe referencing the objects above, optional authored question and related recipes, chosen analysis and display settings; results generated, not embedded facts | `investigation/v1` below, example `docs/arch-01/investigations.v1.json`. Recipe identity can be stable authored ID or canonical content hash in future; pin semantic version and evidence release. |
| Source / access | Original publisher, qualified locator, coverage, data vintage/capture, version/hash and per-field rights disposition; catalog link is not authorization | [publication ledger](../publication/v2026.12/README.md), [data contract](DATA_CONTRACT.md), [EXP-01 source candidates](exp-01/candidate-sources.csv). External data uses separate namespace and review. |

Keep metadata indexes generated from existing authoritative files. Internal discovery can start with all 152 integrated measures; detailed native-series discovery can follow existing chapter definitions. A public index includes only metadata appropriate for exposure (stable ID, plain label, domain, safe definition/availability reason, reviewed source links, permitted controls). Never ship audit ledger, raw values, restricted locators/lineage or hidden chart data for discovery. In WEB-02 review the metadata projection; numeric approval is separate. Search by topic, plain-language question, perspective, date, region and known coverage; show related evidence and what is not available. Do not suggest a relationship merely because a correlation coefficient is high.

## 3. Temporal contract

A selection has **three independent clocks**, not a universal year switch:

- Measurement: native period, actual observation interval and definition (stock snapshot or point reference, interval flow, average, annualized flow, index/rate). Research selected history uses Q3, NOV, SEP, AY, FY, YTD, etc.; labels and exact start/end govern. Different units and growth bases must stay explicit.
- Investigation: requested date range, exact endpoints/anchor, optional target interval, rolling window, and explicit lead/lag/event alignment. Native juxtaposition preserves differing dates; a matched calculation requires an approved common period, compatible definitions and a matched sample. A comparison cannot silently shift to nearest year or substitute a similar statistic.
- Knowledge: approved release ID/cutoff, source release/availability, revision and capture time. Default to pinned as-published vintage; a later restated view is a different explicitly selected evidence set. A series label alone cannot establish common revisions. No look-ahead or splicing. Selected history is periodic snapshots; longer chapter coverage is separate and requires its own review.

Preserve original native observations; when later permitted, align frequencies with documented operator and complete coverage. A true additive flow can be summed over nonoverlapping matching intervals; stocks may use exact end-of-period or approved average; averages/annualized rates, percentages, indexes and ratios require their own method/weights. Do not sum SAAR observations, average incompatible ratios, interpolate a missing period, expand annual values into monthly points, or treat fiscal and academic periods as CY. No automatic lag that maximizes correlation. Explicit positive lag means compare earlier X with later Y; show original timestamps, alignment direction, overlap and sample size. For a single event show context/before/after only if supported; no correlation coefficient. See [SDMX metadata](https://sdmx.org/wp-content/uploads/sdmx-userguide-version2009-1-71.pdf), [ALFRED vintage semantics](https://alfred.stlouisfed.org/help) and [frequency aggregation](https://fred.stlouisfed.org/help/data/understanding-the-data/what-is-frequency-aggregation) (methodology reference, not data-use permission).

## 4. Investigation recipe and response

Version identifiers are independent: `investigation/v1` contract, evidence `release_id`, definition versions, later app version and review manifest. A recipe is data-only, no executable code, embedded numeric claims or arbitrary SQL/API URL. A curated card stores a recipe reference plus scoped prose/claim IDs, context/counterpoint and next routes; reader changes create exploratory recipe state rather than mutate a curated claim or frozen history. A short link may resolve to a canonical serialized recipe; always identify release, parameters and output definition. Future saved/posts remain linked to original immutable version; re-run under a new vintage as a separate comparison, not silent overwrite.

The currently testable subset is **integrated selected snapshots only**, each with its exact year key, definition_version 1 (the existing v1 bundle convention), operation and optional anchor. Broader interval/native/entity/lag operators are specified extension points, not enabled. E.g.:

```json
{
  "schema": "investigation/v1",
  "release_id": "v2026.12",
  "alignment": "native",
  "selections": [
    {"metric_id": "ahe", "definition_version": 1, "year": 2026, "operation": "frozen_percent_change", "anchor_year": 2019},
    {"metric_id": "house_hpi", "definition_version": 1, "year": 2026, "operation": "frozen_percent_change", "anchor_year": 2019}
  ]
}
```

In WEB-02 a reader picks time by supported options, not hardcoded labels; the recipe resolves exact selection keys to actual intervals. Allow only strictly validated schema fields, int year, positive definition version, unique metric/selection identity when needed; no arbitrary executable transforms. Request `alignment=native` to juxtapose differently dated windows, or `same_period` to require all selected intervals and (for changes) anchor intervals match. Equal time intervals do **not** establish equal populations, dimensions, units or economic comparability. Mixed scopes/units may appear in separate labeled panels; quantitative difference/division/association needs its own compatibility rule. Chart view labels, axes, source, cutoff, status, actual windows, anchor and qualification are self-contained; not all chart types apply.

The local conformance resolver returns `schema: investigation-result/v1`, release/cutoff, supplied normalized recipe, `alignment_status` (native, matched, incompatible_periods, incomplete), ordered results (request, `disposition`, `observation_status`, reason, `value` or null, unit, actual interval and anchor if eligible, source IDs and lineage IDs, original field ID for allowed selection). `interpretation: exploratory` separates it from claims; do not publish editorial wording automatically. Result references resolve to existing v1 bundle entries; public rendering must include reviewed definition and source metadata, no raw ledger. Invalid schema/release/version fails closed; absent or unsupported supported-format selections return typed reasons, not a closest observation. This is a reference conformance subset, not a new web API or public bundle.

### Availability and compatibility are orthogonal

| Disposition / result | Behavior |
|---|---|
| allow | Existing reviewed value/comparison, exact lineage; observed/derived/preliminary status separate. |
| not_reviewed | Measure/slot known but no PUB disposition; no value or source payload. |
| blocked / reference_only | Explicit source/field restriction; no value, derivative or hidden refs; approved metadata/link only. |
| unavailable | Structurally absent/missing exact slot, no value; not zero. |
| withheld | Numeric selection's required field or endpoint withheld, no value. |
| unknown_measure | No matching ID in selected release inventory, no substitution. |
| operator_not_enabled | Well-formed request cannot be fulfilled by current approved operator/anchor coverage; no invented transform. |
| incompatible_periods | All selected results eligible but periods/anchor intervals differ for requested matched mode; cannot claim match. Individual approved endpoints can still appear in a clearly labeled native view. |
| incomplete | Not all selected results eligible, so no group alignment statistic. Distinct from an incompatible complete sample. |

Gate precedence: validate recipe and pinned release/version; identify exact measure/slot and review disposition; operator and anchor eligibility (both endpoints and field approvals); then alignment/semantic compatibility; then derive only if operation is cleared and appropriate. Do not expose blocked reasons that contain restricted payloads or infer data from response statistics. Public metadata permission and analytic result eligibility are separate from source observation status. If a selection has no approved claim, show a clearly descriptive result and source; no opinion extrapolated.

### Operator registry (decisions, not promises)

| Operation | Conditions | M1 scope |
|---|---|---|
| Level at exact slot | `allow`; v1 bundle value and refs | Enabled in reference subset. |
| Frozen percent change | Exact reviewed `yoy`, `from_2019`, `from_2022` field and allowed baseline; compare rounded display consistently | Enabled from current publication bundle only, arbitrary anchor that resolves to a reviewed field (e.g. 2024→25 YoY); no additional field clearance. |
| Explicit indexed change, percentage-point change, rolling window, compatible aggregation | Validated dimensional, period, denominator, definition and rights contract; full aligned inputs and missingness rules; reviewed deterministic op with version/lineage | Future operator approval localized to WEB-02 or later PUB scope. Avoid requiring manual clearance of every possible *pair* once a vetted operation and all inputs are explicitly authorized for derivation. PUB-01 only approves named fields; it does not yet authorize fresh calculations. |
| Lead/lag, event windows, descriptive association | Full reviewed comparable series, selected transformation, exact matched sample dates, sufficient N/method/coverage; report sample, range, transform, missingness, any lag, shared-trend and selection bias; no causal model or optimized lag fishing | Deferred until real user need and specific evidence/method review. Native juxtaposition is not a numerical association. |
| Ratios/deflators, cohort conversions, forecasts, causal inference | Requires meaningful denominator/equivalent universe, appropriate distinct model and separately approved evidence/operation | Not general M1 controls; existing reviewed derived fields may be selected as levels. No implied link from global issuer CapEx to national employment, no inferred outcome from aggregate data. |

Use explicit different population and geographic scopes even if periods match. For descriptive association beware nonstationary shared trends and sample selection; [Forecasting: Principles and Practice](https://otexts.com/fpp3/regression.html) illustrates spurious time-series regression. Defer automated discovery/ranking by r or p-value. User may investigate unexpected pairs; refuse an unsupported statistical or causal conclusion, not the question itself.

## 5. Future external-source and sharing boundary

Use external catalogs/links as locators first; keep original publisher and authority distinguishable. Later, a vetted source adapter may resolve a specific source series into the same entity/definition/period/observation model (see [Data Commons observations/facets](https://docs.datacommons.org/api/rest/v2/observation.html)). It must record traceable source locator, timestamp, exact data release/coverage/frequency, units/scope/rights/method, definition mapping and review disposition; keep external exploratory snapshots in a separate source/vintage namespace, cache only when permitted. A fresh external result is not as-published v2026.12. No arbitrary user-supplied connector execution, secret exposure, data-license assumption or uncontrolled outbound fetch. External access is not mandatory for M1, and FRED's [terms](https://fred.stlouisfed.org/legal/) apply; prefer verified original agency data. Preflight and PUB gates continue.

Future product could combine public scrolling/discovery, editor-curated recurring investigations and user-created shared recipes. Social/post/subscription capabilities remain beyond M1/M2 commitments; retain portable identity, attribution, version, provenance and scoped authored interpretation so these can evolve without changing economic records. A post is not a second dataset, an endorsement, ranking by outrage or an unreviewed causal assertion. Public user content, collaboration, accounts, paid collections and recommendation systems require independent product viability, consent/privacy, rights, accessibility, moderation/integrity and operational work. No social/feed infrastructure, backend, monetization or external lookup in ARCH-01.

## 6. Conformance and handoff

Offline fixtures in [investigations.v1.json](arch-01/investigations.v1.json) cover actual selected series/years/statuses plus intentionally unsupported cases. The small reference resolver in [tools/check_architecture.py](../tools/check_architecture.py) uses the existing publication adapter exclusively for numeric data, and read-only metadata/review joins for status. It does not publish a catalog, implement an arbitrary transform engine, fetch data, clear a new claim or modify the v1 adapter. Results are local test output; no new committed numeric table.

| Design case | What it demonstrates |
|---|---|
| Wage/CPI & HPI | Matched November wage/CPI vs separate September HPI; authorized 2019/2022 changes, mixed-period rejection; median missing/withheld, user-selected 2024→25 existing YoY; unapproved 2023 baseline. |
| Talent + employment | Actual AY intake/OPT, FY H-1B/PERM and November payroll inventory; currently unreviewed numeric selections. In future preserve stocks/flows, different universes, no linked-cohort conversion. |
| Investment + physical demand | Four hyperscalers global Jan–Sep vs national information payroll, October construction and Jan–Oct electricity/imports; not cleared yet; use metadata/status, no AI-specific causation. |
| Kansas/Buffalo | Tertiary extensibility only: specific project date and institution-level graduate **admissions** not established in these measures, do not substitute national counts or infer correlation. A future original-source adapter could address some gaps; [IPEDS](https://nces.ed.gov/ipeds/) graduate enrollment need not be admissions. |
| Invalid request | Unknown definition/release, unrecognized keys, withheld anchor, operators and unavailable slots can't supply unapproved numbers. |

Run from repo root:
```sh
python -m tools.check_architecture
python -m unittest discover -s tests
```

WEB-02 after PR review: implement a simple independent discovery entry (including safe coverage states beyond six curated measures), view and related/counterpoint routes, supported comparisons/time choices, source/table/share/export. Reuse v1 adapter; wire the small recipe contract to safe metadata and actual UI in a separately scoped unit. Consider a localized publication review to clear additional evidence/operations, not wholesale data collection. WEB-03 tests a distinct cross-domain investigation (capital vs work/talent/physical demand) with the same semantics; assess chart needs after both slices. No automatic progression or deployment. M1 gate: diverse ordinary-reader tasks (understand one contrast, explore another perspective, change a supported range, find contrary evidence or gap, verify and share), actual responsive/keyboard review and evidence/rights/build checks; judge comprehension not engagement. Architecture examples alone are not UX validation.
