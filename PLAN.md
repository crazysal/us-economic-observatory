# US Economic Observatory — canonical plan

## Purpose and current phase

Help people understand why different people experience the same economy differently. Connect economic evidence across output, labor, households, population, resources, markets and fiscal standing; preserve longitudinal context, uncertainty and source traceability. No political theater, predetermined conclusions or investment recommendations.

**Checkpoint (2026-12-28): Phase I accepted; Phase II foundations defined by PROD-00 ([#38](https://github.com/crazysal/us-economic-observatory/issues/38)) and PUB-01 ([#42](https://github.com/crazysal/us-economic-observatory/pull/42)); M1 prototype and reconciliation merged to dev; ARCH-01 accepted on dev; WEB-02A accepted on dev ([#50](https://github.com/crazysal/us-economic-observatory/pull/50)); WEB-02B composable investigation increment accepted on dev ([#52](https://github.com/crazysal/us-economic-observatory/pull/52)); WEB-03 four-vertical experience epic ([#53](https://github.com/crazysal/us-economic-observatory/issues/53)) scoped, with the design foundation ([#54](https://github.com/crazysal/us-economic-observatory/issues/54)) defining the proposed experience and sequencing for review.** The inaugural evidence vintage is v2026.12, cutoff December 26 (Pacific). All twelve chapter packs and INT-01 were accepted and merged ([PR #37](https://github.com/crazysal/us-economic-observatory/pull/37), commit [150822e](https://github.com/crazysal/us-economic-observatory/commit/150822e383e9f5ad37d8a1da478ac59824dc7d7f)). This closes research acquisition/integration, not a public release or independent claim/rights audit.

## Start here

| Need | Canonical reference |
|---|---|
| Understand the evidence | [Chapter index](README.md#evidence-completed), [integration](research/v2026.12/INT-01/README.md), [rolling scorecard](research/v2026.12/INT-01/scorecard.md) |
| Product purpose, audience, priorities and non-goals | [Product charter](docs/PRODUCT_CHARTER.md) |
| User journeys, depth and experience requirements | [Experience specification](docs/EXPERIENCE_SPEC.md), [WEB-03-00 baseline audit and storyboards](docs/web-03/experience-review.md) |
| Why the prototype direction changed; external reuse and evidence coverage | [EXP-01 reconciliation](docs/ECOSYSTEM_RECONCILIATION.md), [coverage crosswalk](docs/exp-01/catalog-crosswalk.csv), [candidate sources](docs/exp-01/candidate-sources.csv) |
| Delivery milestones and next work | [Product roadmap](docs/PRODUCT_ROADMAP.md); [GitHub issues](https://github.com/crazysal/us-economic-observatory/issues) are the live task tracker |
| Product data boundary, audit and publication | [Publication contract](docs/PUBLICATION_CONTRACT.md) |
| Software design, stack, provider boundary, app build | [Software architecture](docs/SOFTWARE_ARCHITECTURE.md), [app runbook](web/app/README.md) |
| Semantic model, supported queries, time/eligibility and shareable investigation recipes | [ARCH-01 contract](docs/SEMANTIC_EXPLORATION_CONTRACT.md), [conformance examples](docs/arch-01/investigations.v1.json) |
| Authorizations, branches, review and checkpoints | [Review and release](docs/REVIEW_AND_RELEASE.md), [AGENTS.md](AGENTS.md) |
| Future research acquisition | [Research protocol](docs/RESEARCH_PROTOCOL.md), [data contract](docs/DATA_CONTRACT.md), [chapter preflight](docs/CHAPTER_PREFLIGHT.md), [recurring runbook](docs/OBSERVATORY_RUNBOOK.md) |

## Phase I — completed baseline

The original study asked where the US economy stands entering 2027, especially whether output, capital, jobs, demographics and purchasing power diverged. ADM-00, FND-01/02, ADM-01, CH-01–12 and INT-01 are accepted. The [historical work queue](config/backlog.json) retains the original scope, dependencies, accepted PRs and superseded tasks; [midpoint review](docs/MIDPOINT_REVIEW.md) is historical. The cutoff and run config remain immutable.

Research scope: rolling 2022–26 trajectory, fixed 2019/2022 anchors, older context where meaningful; national, states/metros and documented international comparators; matched periods, levels and real/nominal/per-capita measures, with explicit FY/AY/YTD differences and status. Reuse localized chapter preflights and qualified provenance. All original accepted evidence, figures, scripts, manifests and reproducibility checks stay intact. Historical documents may describe draft status or the old next steps as of their own review.

INT-02 (forecast scenarios), REL-01 (PDF-first assembly), REL-02 (old release audit) are superseded, not delivered. Their useful audit and release requirements survive in the publication contract and M0/M2/M3 roadmap. Forward monitoring and retrospective tests replace speculative forecasts as the default. No tag or published site/PDF yet.

## Phase II — product and public value

- M0: product foundations and publication evidence boundary.
- M1: UX-01/WEB-01 real-data publishing prototype → EXP-01 ecosystem/internal evidence reconciliation → ARCH-01 semantic exploration contract → WEB-02A application foundation and single-measure explorer → WEB-02B composable exploration → WEB-03 experience foundation, bounded vertical work and second cross-domain slice → reader/maintainer review. These are scoped sequentially, not automatic assignments. Prototype #44 and EXP-01 #46 consolidated into dev; #43 dev → main promotion held for re-scoping. ARCH-01 issue [#47](https://github.com/crazysal/us-economic-observatory/issues/47); check GitHub for live state.
- M2: usable public snapshot, selected stories, evidence explorer, portable chart/data exports; launch only after independent quality/rights review and explicit approval.
- M3: immutable publication archive and repeatable vintage updates, comparison and retrospective evaluation.

WEB-03 now has four independently evolvable product responsibilities: indicator knowledge (Ingredients), analytical composition (Pot), editorial investigation intent (Recipe, distinct from the existing computational recipe), and answer-first presentation (Serving). They share one reviewed evidence backbone, not four services or a forced reader workflow. The [experience specification](docs/EXPERIENCE_SPEC.md) owns proposed navigation and state boundaries; the [WEB-03 epic](https://github.com/crazysal/us-economic-observatory/issues/53) indexes the authorized-slice backlog. The original second cross-domain validation remains required for M1; advanced graphs/pair analysis may be deferred explicitly. Resolve the design gate and authorize only the next bounded work unit.

Details and gates: [product roadmap](docs/PRODUCT_ROADMAP.md). Do not treat the roadmap as a running job or authorization for a future task. No implementation until its issue is explicitly authorized; no new data collection without an approved vintage and chapter scope.

The first cumulative application is React + strict TypeScript + Vite, static-deployable but content-driven, with an asynchronous evidence provider; see [software architecture](docs/SOFTWARE_ARCHITECTURE.md). The publication layer uses reviewed evidence, not duplicated economics. Make semantic discovery independent of selected stories: use existing measures and series definitions, coverage/dimensions, relationships, explicit comparability and default-deny publication eligibility. The ARCH-01 contract models a curated story and user-customized view as the same pinned investigation recipe. Long-term curated collections, shared investigations and subscriptions are hypotheses in the charter, not current features. Research history extends beyond fixed summary windows; expose time selection and value only where supported. External catalogs and vetted tools inform gap identification and later acquisition, not automatic ingestion. A brief printable summary is secondary; a comprehensive PDF is optional. Maintain one repository, separate evidence and product version identities, and stable archived release links.

## Decision and status ownership

This plan is the stable entry point. Product docs own rationale and acceptance boundaries; issues own live state and decisions; PRs own exact evidence of implementation and review; release manifests own immutable public artifact identity. No duplicate live status spreadsheet or board. The Phase I JSON is a historical work ledger, not the Phase II tracker. A later agent starts from the current base branch, this plan and its authorized issue, not from chat history. On handoff, use the README and linked canonical docs to reconstruct decisions; record substantive product/architecture changes in the appropriate durable document during each PR rather than merely a chat or status note.
