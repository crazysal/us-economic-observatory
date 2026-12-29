# WEB-03-00 — baseline audit and experience storyboards

Design review companion to [experience requirements](../EXPERIENCE_SPEC.md), [roadmap](../PRODUCT_ROADMAP.md), and [WEB-03-00 #54](https://github.com/crazysal/us-economic-observatory/issues/54) under [epic #53](https://github.com/crazysal/us-economic-observatory/issues/53). Review against WEB-02B accepted [dev a3a461a](https://github.com/crazysal/us-economic-observatory/commit/a3a461af699e2eb4aaac3c51cbcb241420d80c86) / [PR #52](https://github.com/crazysal/us-economic-observatory/pull/52). Evidence vintage v2026.12, cutoff December 26 Pacific. These are **proposed low-fidelity wireframes and traced examples**, not an implemented application or approved new editorial claims.

## 1. What we actually reviewed

- Maintainer's qualitative observation: one unfamiliar reader was attracted to the questions on the landing page but needed guidance after opening a question. Specific issues reported: multi-measure text/number load, unfamiliar CPI/household basket terminology, index versus percentage change, indiscriminate green coloring, difficult compare navigation. This is discovery feedback, not a timed or representative reader trial.
- Retrieved GitHub [accepted WEB-02B App review checks run 52465244485](https://github.com/crazysal/us-economic-observatory/actions/runs/52465244485) artifact `web-review` ID 18121171898 using the GitHub artifact connector. Run head is the exact baseline commit. Downloaded ZIP digest verified against listing: `sha256:4cde50fcbc2db034e07bfd749bb9ffb589ea29b5f206f9b1182adcbfb1fa564c`. [Artifact link](https://github.com/crazysal/us-economic-observatory/actions/runs/52465244485/artifacts/18121171898) is temporary (per CI retention), not a permanent hosted preview. No binary/generated evidence added to Git.
- Inspected actual rendered desktop and Pixel 7/mobile CI captures: `test-results/explorer-compose-independe-083f2-and-export-exact-selections-{desktop,mobile}/composable.png` (1280×2844, 1082×11855 image pixels) and `test-results/explorer-search-choose-a-m-d9a42-ence-and-reopen-shared-view-{desktop,mobile}/exploration.png` (1280×2119, 1082×9014 image pixels). Full-page screenshot dimensions are not viewport dimensions or task timing. Desktop test viewport 1280×900; mobile emulated Pixel 7, not a physical device. Those screenshots were captured after editing/searching, not on the initial landing click. Read the exact [Playwright journeys](../../web/app/tests/explorer.spec.ts), [config](../../web/app/playwright.config.ts) and merge commit source to trace initial and subsequent interactions.
- Inspected the accepted build's `dist/evidence/v2026.12.json`: 152 catalog definitions, 123 approved selections (42 levels, 81 changes), six measures with approved numeric fields; no claims object, not a complete native history. Numerical examples below are rounded display readings of that approved artifact with field IDs and actual periods, not new calculations/clearance. [PUB claims ledger](../../publication/v2026.12/claims.csv) remains the interpretation authority.
- Attempted fresh local browser walkthrough: served extracted immutable `dist/` with `python -m http.server 8765 --bind 127.0.0.1 --directory baseline0300/dist`; Playwright launch with system Chromium failed because the executable target `/usr/lib/chromium/chromium` is missing; `python -m playwright install chromium` failed with HTTP 403 at the browser download CDN. Direct git transport also failed certificate verification; used connector source and artifact instead, did not disable TLS. **No fresh interactive browser run, user timing or new regression pass is claimed.** The screenshot inspection and existing CI assertions are distinct from new observed reader behavior. Subsequent UI PRs must perform actual refreshed local/CI mobile and desktop walkthroughs, then X3 reader trial.

### Annotated friction and retained strengths

| Journey / finding | Evidence from baseline | Why it matters / target and work unit |
|---|---|---|
| Landing → question | [Explorer.tsx](../../web/app/src/features/explorer/Explorer.tsx) renders top-level hero for both landing and result. Curated button opens the recipe in `/explore?view=...`; curated prompts disappear after entry. In edited desktop screenshot the generic hero and clearance count occupy roughly first 300 image pixels before the workspace; in mobile full-page capture the hero and coverage block dominate the start. Initial question-entry display inferred from exact source and existing tests, not a new screenshot. | Keep engaging home questions; shrink shell on result, persistent question, qualified answer and primary visual immediately. D1/C1; design as reading surface. |
| Pay comparison → three measures | [InvestigationWorkspace](../../web/app/src/features/explorer/InvestigationWorkspace.tsx) displays action row, alignment box, summary row per selection then a card stack. Desktop screenshot shows all of that ahead of first card; mobile capture has the header with actions, comparison status and long multi-line summary before the per-indicator controls. Individual chart in multi-selection is behind “Explore chart and evidence”; `InvestigationPanel` repeats title, scope and controls. | Preserve exact dates/statuses but don't duplicate per-indicator blocks up front. Primary combined visual for suitable results, coordinated/endpoint alternatives; D1/D2. |
| Choose baseline / level | [PeriodSelector](../../web/app/src/components/PeriodSelector.tsx) provides separate observation, “Observed level / Percent change” and baseline controls for each measure. Selecting an observation without compatible anchor switches to level. Screenshot of independent measure shows selector row before stat, then chart. Exact review limits and baseline note are strengths. | Reader needs one simple shared lens, human labels and explicit account of any representation fallback; preserve independent advanced choices, never silent fallback. B2/A1. |
| Edit comparison / scope | In accepted test, change only pay to 2022; CPI still 2019; exact-period mismatch visible; native mode can be selected. Edited screenshot visibly reads “Your investigation” with mismatched anchors. `sameRecipe` exact equality controls curated title. | Question should persist, answer should not. Clear change status and exact differing period labels; no claim for mismatched group and explicit reset. C1/C3/B2. |
| Increase/decrease visual semantics | CSS in [app.css](../../web/app/src/styles/app.css) assigns the same accent to `.stat strong` and `.summary-value`; the viewed edited screenshot shows three positive values in accent. Source inspection indicates sign-independent styling; no negative-value screenshot claimed. | Stable series identity vs signed direction, context not good/bad; direct +/−/up/down labels and contrast. D2. |
| Discover/share | Dedicated source/table disclosure exists within each card, `DiscoveryPanel` has search/topic/cleared-only and status; in composed view selecting a measure adds or replaces instead of opening an independent profile. CI test covers new international enrollment denied, unavailable median 2026, export denied cell null/empty source refs, reload exact URL, back navigation, replacement/removal and keyboard skip. | Keep safe catalog and portable recipe, separate indicator profile from Add action; action to compose with reason; share exact recipe and depth accessible. A1/A2/B1/D3. |
| Mobile reading order | CSS uses `.workspace-grid.has-selection .detail { order: -1; }` on narrow screen, which improves visual priority but DOM still lists discovery first; potential mismatch in reading/focus order needs actual keyboard/screen-reader review. Screenshot shows vertically stacked stat/actions and source depth; mobile output is full-page, not proof of task usability. | Prefer logical DOM reading/focus order matching visual. Dedicated compose screen; accessible disclosure and focus restoration. D1/D3. |

Source/behavior checks already in [WEB-02B test](../../web/app/tests/explorer.spec.ts) and accepted CI are useful regression baselines, not reader comprehension evidence. Preserve the single provider, precise status/period/source display, exact shared selection, keyboard support and safe exports. No hotfix to Windows checkout or Node engine baseline under this design task.

## 2. Connected screen anatomy (proposed)

The following diagrams represent content hierarchy and interaction, not pixel styling or a copy of another site's interface. The ordinary reader opens a result as a complete screen; a self-directed reader can independently open a profile or composition.

```text
DESKTOP — Questions / Investigation (result)
┌─────────────────────────────────────────────────────────────────────────┐
│ Observatory               Questions   Indicators   Compose   v2026.12 │
├─────────────────────────────────────────────────────────────────────────┤
│ ← Questions                                                            │
│ [Persistent question]                                                   │
│ [Scoped answer / exploring / insufficient]   [pinned cutoff and scope]  │
│ [Primary caveat close to answer]                                         │
│                                                                         │
│ Compare with [reviewed time lens]       [Edit evidence]                  │
│ ┌──────────────────────── PRIMARY VISUAL ─────────────────────────────┐ │
│ │ Direct labels, date/anchor, units, sign/missingness, accessible text │ │
│ └──────────────────────────────────────────────────────────────────────┘ │
│ What it means · [term/profile]        Contrary evidence · [related Q]   │
│ [Data & sources]   [Share result]      [Reset to reviewed comparison]   │
└─────────────────────────────────────────────────────────────────────────┘

MOBILE — same reading order             COMPOSE — separate route/panel
┌───────────────────────┐               ┌───────────────────────────────┐
│ Question   Indicators │               │ ← Result · [question/context] │
│ Compose · vintage     │               │ Compare against [time lens]   │
│ ← Questions           │               │ Focus / benchmark / context  │
│ [Question]            │               │ [selected measure + scope]   │
│ [Answer / status]     │               │ [add/replace] [profile]        │
│ [Scope + caveat]      │               │ Alignment / compatibility    │
│ [Time lens] [Edit]    │               │ [Advanced per-measure edits]  │
│ [Visual]              │               │ [Cancel] [Apply / view result]│
│ [Meaning / contrary]  │               └───────────────────────────────┘
│ [Data and sources]    │
│ [Share] [Related]     │               INDICATORS — independent route
└───────────────────────┘               Search by concept → topic group
                                        Profile → relationship / why
                                        [Explore] or [Add to comparison]
                                        ← return to exact invoking view
```

Use short labels and content-driven layout. No mandatory card count, no visual-only differentiation or requirement to see every fact above the fold. Claim/caveat and primary visual must lead the result; don't hide material scope under a detail toggle. Screen-size and language samples need real critique within each vertical's issue. A three-destination navigation with contextual Result is the proposed default, not a requirement that the user work through a four-screen staircase.

## 3. Journey W — “Has pay kept up with prices?”

**Reader intent:** a lay reader wants to understand the difference between a bigger paycheck and purchasing power, not assemble tickers. Entry: Questions → existing `pay-and-prices` ID. Data: national private nonfarm average hourly pay (AHE, not matched-worker income), all-items CPI-U seasonally adjusted, and reviewed CPI-adjusted AHE proxy (derived from those inputs, not a third independent corroboration). The opening result uses matched November slots.

Wireframe (proposed language; numerical examples from approved v2026.12 fields, possible finding wording requires C1/C2 review):

```text
Has pay kept up with prices?
November 2019 → November 2026 | US | v2026.12 (cutoff Dec 26)
Example takeaway: Average hourly pay rose more than overall prices;
the inflation-adjusted hourly pay proxy rose much less.
[Wage input preliminary; averages do not represent the same people
 or individual household purchasing power.]

Compare with: [2019 pre-pandemic] [2022 transition] [Latest year]
        Change since selected starting month (%)
        Pay (nominal)            +34.44%   ↑
        Overall prices (CPI-U)   +30.76%   ↑
        Inflation-adjusted pay    +2.82%   ↑
        [Combined discrete reviewed snapshots if time+unit eligible;
         otherwise aligned endpoint visualization as shown here.]
What does this mean? Why a bigger paycheck may buy only a little more.
[What is CPI?] [How is real pay estimated?] [Edit evidence]
Counterpoint: latest reviewed year may tell a different story → [Recent pay]
[Data & sources: precise field IDs, November endpoints, BLS, status]
```

**Example field references / exact scope** (rounded two decimals for storyboard, not new stored values):

| Lens | AHE | CPI | Real AHE proxy |
|---|---:|---:|---:|
| Nov 2019→Nov 2026 | +34.44% | +30.76% | +2.82% |
| Nov 2022→Nov 2026 | +16.09% | +12.86% | +2.86% |
| Nov 2025→Nov 2026 | +2.97% | +3.73% | −0.73% |

Provider field IDs respectively `{ahe,cpi,real_ahe}:2026:from_2019`, `...:from_2022`, `...:yoy`. Actual endpoints are Nov 1–30 in each selected year. AHE/real AHE latest-input comparisons preliminary, CPI derived, all units percent. Source [BLS hourly earnings](https://data.bls.gov/timeseries/CES0500000003), [BLS CPI-U](https://data.bls.gov/timeseries/CUSR0000SA0) and [real earnings release](https://www.bls.gov/news.release/archives/realer_12102026.htm) as carried in the artifact/ledger. Proposed lead copy for 2019/2022 references `worker_pay_prices`; that ledger claim requires both anchors, not simply one row. **Do not expose the entire compound claim as the single-anchor current finding until scoped wording and applicability or full evidence context are reviewed.** The neutral fallback can show the individual allowed values, without a reviewed narrative. For recent 2025→26 the `worker_pay_recent` three YoY fields and preliminary qualification are exact candidates for C1/C2. This is not the percentage-point difference between nominal and CPI; real proxy is a previously reviewed derivation.

| Reader action | Target response / next surface |
|---|---|
| Tap “What is CPI?” | Inline summary + A1 profile link: CPI tracks change in prices of a consumer basket for defined population; not dollar price of groceries or your personal spending. “Reported index” example 337.196, 1982–84=100 (`cpi:2026:value`, Nov 2026, observed). A relative index level is not 337% inflation. Food CPI is one component/context, not entire cost. Keep exact definition/scope and BLS URL in profile. Back retains comparison. |
| Change shared lens 2019→2022 | B resolves three exact allowed from_2022 fields, dates and statuses; no change of definition/vintage, no interpolated observation. C rematches scoped claim or shows unreviewed-answer fallback. D updates primary visual, labels and qualification as one result, not stale text. |
| Change “Latest year” | B resolves Nov 2025→26. D distinguishes real pay decline using signed label/color, does not imply every increase is good. Candidate reviewed recent-pay wording only with all required fields and guardrail. Opposite lens is counterpoint, not contradiction caused by error. |
| Open Edit evidence → add food CPI (benchmark/context) | A2 suggests why a narrower price component matters; user explicitly adds exact eligible `food_cpi` selection. B shows current alignment, C marks edited answer until rematched; D integrates relevant result or context panel rather than four full cards. Food CPI +33.74% Nov 2019→26 (`food_cpi:2026:from_2019`, derived), no personal expenditure inference. |
| Advanced: change only pay to 2022 while CPI/real pay retain 2019 | B identifies incompatible matched anchor dates, offers explicitly native display or reset. No matched group finding. Title stays original question, status "Exploring a different comparison"; show allowed standalone values with each date, not previous answer. |
| Add an unavailable/unreviewed marker | Show reason and optional remove/replace; incomplete comparison cannot be said to have a reviewed answer. No hidden values. |
| Data & sources / Share | D3 exact selected periods, field IDs, original source/status, table, copy link preserving ordered recipe/vintage; any future authored context persistence uses C1 versioned scope; reopening legacy recipe still works. |

**Mobile variation:** question/answer and key caveat precede a compact lens; text alternative and primary graphic; glossary and detail below. Compose is a separate focused route rather than four columns of selectors. On returning, focus the result heading or previous trigger as appropriate; no resetting anchor or question.

Proof targets (later actual test): can reader paraphrase the answer, tell price level vs change, identify latest-year counterpoint and what it does not establish, and return after changing a lens?

## 4. Journey H — “Have pay and house prices moved together?”

**Reader intent:** compare house price changes with pay without overstating affordability. Entry: Questions → `pay-and-housing`; the initial authored recipe uses native periods because house prices use September and pay November. Source [FHFA purchase-only HPI](https://www.fhfa.gov/document/d/hpi/fhfa-house-price-index-report-2026q3#page=40) and BLS AHE. National house-price repeat-sales index, not median dollar price or mortgage payment. Both latest inputs preliminary for these changes.

```text
Have pay and house prices moved together?
Compare changes since 2019 · separate months · v2026.12
Candidate scoped finding: House prices grew faster than hourly pay
from the 2019 selected observations. Not a housing affordability score.

  House prices         +63.78%   Sep 2019 → Sep 2026
  Hourly pay           +34.44%   Nov 2019 → Nov 2026
  [two coordinated endpoint marks/panels, common percent scale where
   appropriate for magnitude but visibly different dates, no match claim]

What if we start in 2022? [Show 2022]    [Edit evidence]
  Purchase-only HPI     +15.50%   Sep 2022 → Sep 2026
  Hourly pay            +16.09%   Nov 2022 → Nov 2026
[Why affordability is more than this comparison] [Household income]
[Data and sources: both actual windows, FHFA/BLS, preliminary]
```

Fields `house_hpi:2026:from_2019` and `ahe:2026:from_2019`; `house_hpi:2026:from_2022` and `ahe:2026:from_2022`. Actual Sep 1–30 and Nov 1–30 intervals. The approved `worker_home_prices` claim requires all four fields; 2019 alone must not be shown as the full claim until a scoped clause is reviewed, or both anchor scopes explicitly accompany the full claim. Showing the two windows separately communicates baseline sensitivity; not a common-period affordability computation or evidence of causal relation.

| Reader action | Target response |
|---|---|
| View 2022 | Keep native months and pinned release; change exact anchors, show reversal of relative magnitude only within approved wording/applicability; two native views may coexist as explicitly different scopes. |
| Ask for same-period chart | Incompatible exact periods. No common-period conclusion or ratio; offer keep native display or choose available comparable window. Do not pair September HPI and November AHE because year labels match. |
| Ask for X vs Y | B3 unavailable in current approved pair scope; explain what one pair would mean (matched actual observation interval), no nearest-month match or regression. A future design may show independently labeled axes + sample metadata, not present values as an available computed scatter. |
| Ask “Can I afford a house?” | Distinguish price index vs affordability, incomes, financing, regional and household context. Mortgage reference-only and rent blocked at this release; no mortgage amount/interest calculation or personalized advice. Related household income question has different annual period/scope. |
| Verify / share | Exact Sep and Nov anchor/end, preliminary statuses, rights-reviewed sources, native alignment in share/export. Return to original question or independent HPI profile. |

For mobile, replace side-by-side panels with stacked coordinated endpoint values and direct month labels, not a horizontally scrolling table or misleading shared x-time axis. Reader should recognize that conclusion depends on time anchor and that price/pay increase alone doesn't answer affordability.

## 5. Journey I — independent profile → composition → exploratory result

**Reader intent:** “What happened to groceries?” Start at Indicators with search `groceries`, not a chosen story. A1 uses known aliases `food_cpi`, `cpi` with topic and cleared-only filter. Example profile:

```text
Indicators / Cost of living / Food-at-home prices
What this measures: US city average food-at-home CPI-U, seasonally adjusted;
not restaurants, not your particular spending, not entire CPI.
Available: reviewed November snapshots and exact change fields · v2026.12
[Reported index] [Change since reviewed start]
[Explore this indicator] [Add to composition]
Related measurements (curated types, provisional design):
  Overall CPI — category/context (food is one component, not entire basket)
  Hourly pay — meaningful benchmark for a purchase-power question;
               compare only qualified growth, not dollars vs index
  Real AHE proxy — reviewed derivation uses AHE and all-items CPI,
                   not food CPI alone
[Definition / source BLS] [Related question: pay and prices] [Back]
```

Actual metric IDs/definitions from accepted publication bundle. Proposed labels for edge type and editorial relationship rationale await A2 review; none imply tested statistical association or causality. A2 must separately record directional derivation, source, exact scope, review/disposition and limitations. No edge-by-correlation mining, no mandatory graph. Show the local readable list first; A3 may prototype graph vs list.

```text
Compose a comparison                         ← food profile
Question context: independent exploration (no reviewed question answer yet)
Focus: Food-at-home CPI       Benchmark: hourly earnings
Compare with [2019]            Mode: changes over time (approved)
Matched November slots | national scopes are distinct
[Add related/context] [Replace] [Advanced: independent periods]
[Cancel] [View result]
  → Result: Exploring selected changes; no reviewed answer for
    this exact custom combination unless a scoped claim applies.
    [one primary compatible comparison; actual dates and definitions]
    [Data & sources] [Share exact recipe] [Edit] [Related question]
```

`food_cpi:2026:from_2019` (+33.74%) and `ahe:2026:from_2019` (+34.44%, preliminary) are individually allowed, not proof that an individual can afford a particular grocery basket. Current compound `worker_grocery_prices` requires additional CPI and both anchors; don't auto-attach it. B1 role assignments separate focus/benchmark from chart axis; selected changes can be compared descriptively when exact windows align but not infer a personal consumption ratio.

Checks for this journey:
1. Searching for student-related measure `od_new` returns catalog metadata, `not_reviewed` for current slots and no value or restricted source/period; choosing it can lead to an honest nonnumeric exploration, not a fabricated result. Adding to a group makes it incomplete unless explicitly excluded as nonnumeric context with no value/claim implication.
2. Explore median income: latest reviewed 2025 annual household money income, `median_income:2025:yoy` +2.64% vs 2024 (both annual calendar years, derived, 2025 dollars underlying levels). Request 2026 = unavailable, no estimate; 2019/2022 change blocked/unsupported as appropriate, not inferred. Counterpoint has different universe from recent average hourly pay. Census publication rounds to 2.6%; don't mix rounded publisher statement and displayed precision without attribution. No sample-level inference.
3. In independent draft, add a compatible metric, undo/cancel leaves previous committed query exactly untouched. Apply creates validated exact v1 selection and result; Share retains release/order/anchor/status, Back restores previous committed state. If started from existing investigation, contextual return link must restore exact original recipe, not just home. No newly promised persistent draft state.
4. A profile link works directly from known release, and a reader can move to a related question or return. Mobile profile uses readable semantic list and source/availability explanation before deliberate Add/Explore. No 152-item list in result.

## 6. Journey X — distinct capital/work/physical-demand validation (sketch only)

**Potential question:** “Where is large business investment showing up—in work and in physical infrastructure?” Original WEB-03 objective: evaluate a distinct domain/period story with the same architecture. Use approved v2026.12 inventory only after X1 localized clearance/claim decision. Initial candidates `four_capex`, `information`, `dc_construction`, possible talent or electricity context. Accepted app projection has `definition: null` and `not_reviewed` for these measures (no numeric result or approved period payload); do not show figures or empirically assert relationships now. [ARCH-01 design cases](../SEMANTIC_EXPLORATION_CONTRACT.md#6-conformance-and-handoff) describe candidate native periods/universes; X1 verifies exact scope and selects the minimum story.

```text
Where is large business investment showing up?
Current answer: Evidence for this comparison has not yet been cleared.
The observatory can identify candidate indicators; numerical comparison
will require a targeted review.

  Investment: selected global issuer cash PP&E (not US-only AI CapEx)
  Work: US information payroll (not the same firms or cohorts)
  Physical demand: US data-center construction / electricity candidate
  [not reviewed — show permitted profile metadata only, no chart values]
What would distinguish explanations? investment timing, work scope,
physical demand, possible lag; none tested by this empty view.
[View indicator candidates] [Evidence availability] [Related question]
```

After X1 approval only: C2-style scoped explanation and counterpoint (not automatically from positive investment/negative jobs), B composition mode native when periods differ; D2 coordinated panels if units/universes incompatible. Expected candidate scope per ARCH-01: selected issuers global Jan–Sep flows vs national November payroll and Oct/YTD physical demand; exact actual date labels and definitions per newly approved provider fields. Never infer linked cohorts, attribute global CapEx to particular US jobs or AI-only burden, substitute nonmatching periods or calculate causal effects; absence can be a legitimate answer. Test distinct slices reusing same A/B/C/D components rather than hardcoded second app, and X3 reader can explain what cannot be concluded.

## 7. Design review and handoff

**Requested decisions before implementation:** approve or revise (1) three navigation destinations + contextual result rather than four required tabs, (2) separate question context / exact computation recipe / result / applicability / presentation identities, (3) a default shared time lens with independent exceptions explicitly visible, (4) answer-first fit-to-evidence visual grammar and claim matching that fails closed, (5) serial work ordering in [roadmap](../PRODUCT_ROADMAP.md#web-03--four-vertical-evolution). A1 is recommended next work unit after this gate; C1/C2 then D1 can address first-click friction using existing valid results without waiting for A3/B3. Only separately authorized work starts.

**Review checkpoints for later implementations:** 
- A1/A2: unaided concept search, plain measure definition and why a neighbor is useful; distinguish review state, semantic/derived/statistical/hypothetical relation and actual chart compatibility.
- B1/B2: add an intentional benchmark, apply/cancel/back; change shared lens, understand anchor/level/annual rate and exact status; deliberately incompatible native/matched case; same recipe round trip.
- C1/C2/C3: persistent question, appropriate scoped claim or honest fallback on edit, counterpoint and traceable wording, no stale answer when a required field disappears.
- D1/D2/D3: answer at opening (~30s comprehension target, not measured now), meaningful main visual, sign/direction and time/units, actual mobile/keyboard, source/qualification and export. More indicators don't grow introductory cards linearly.
- X1/X2/X3: narrow rights/claim and comparison approval, distinct cross-domain story using shared model, unassisted small reader trial with negative cases and recorded confusion/assistance. Explicit P2 continue/defer decision. Do not claim representative/statistical UX validation.

There is no need for a redesign of the entire app, generic dashboard, backend, graph database, unapproved operator/claims or broad data expansion to reach these gates. This document records design decisions for review; GitHub issues and PRs track work. No subsequent implementation or deployment authorization is implied.
