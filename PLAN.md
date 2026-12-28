# US Economic Observatory — canonical plan

## Purpose and current phase

Help people understand why different people experience the same economy differently. Connect economic evidence across output, labor, households, population, resources, markets and fiscal standing; preserve longitudinal context, uncertainty and source traceability. No political theater, predetermined conclusions or investment recommendations.

**Checkpoint (2026-12-28): Phase I research accepted; Phase II product foundations defined by PROD-00 ([#38](https://github.com/crazysal/us-economic-observatory/issues/38)).** The inaugural evidence vintage is v2026.12, cutoff December 26 (Pacific). All twelve chapter packs and INT-01 were accepted and merged ([PR #37](https://github.com/crazysal/us-economic-observatory/pull/37), commit [150822e](https://github.com/crazysal/us-economic-observatory/commit/150822e383e9f5ad37d8a1da478ac59824dc7d7f)). This closes research acquisition/integration, not a public release or independent claim/rights audit.

## Start here

| Need | Canonical reference |
|---|---|
| Understand the evidence | [Chapter index](README.md#evidence-completed), [integration](research/v2026.12/INT-01/README.md), [rolling scorecard](research/v2026.12/INT-01/scorecard.md) |
| Product purpose, audience, priorities and non-goals | [Product charter](docs/PRODUCT_CHARTER.md) |
| User journeys, depth and experience requirements | [Experience specification](docs/EXPERIENCE_SPEC.md) |
| Delivery milestones and next work | [Product roadmap](docs/PRODUCT_ROADMAP.md); [GitHub issues](https://github.com/crazysal/us-economic-observatory/issues) are the live task tracker |
| Product data boundary, audit and publication | [Publication contract](docs/PUBLICATION_CONTRACT.md) |
| Authorizations, branches, review and checkpoints | [Review and release](docs/REVIEW_AND_RELEASE.md), [AGENTS.md](AGENTS.md) |
| Future research acquisition | [Research protocol](docs/RESEARCH_PROTOCOL.md), [data contract](docs/DATA_CONTRACT.md), [chapter preflight](docs/CHAPTER_PREFLIGHT.md), [recurring runbook](docs/OBSERVATORY_RUNBOOK.md) |

## Phase I — completed baseline

The original study asked where the US economy stands entering 2027, especially whether output, capital, jobs, demographics and purchasing power diverged. ADM-00, FND-01/02, ADM-01, CH-01–12 and INT-01 are accepted. The [historical work queue](config/backlog.json) retains the original scope, dependencies, accepted PRs and superseded tasks; [midpoint review](docs/MIDPOINT_REVIEW.md) is historical. The cutoff and run config remain immutable.

Research scope: rolling 2022–26 trajectory, fixed 2019/2022 anchors, older context where meaningful; national, states/metros and documented international comparators; matched periods, levels and real/nominal/per-capita measures, with explicit FY/AY/YTD differences and status. Reuse localized chapter preflights and qualified provenance. All original accepted evidence, figures, scripts, manifests and reproducibility checks stay intact. Historical documents may describe draft status or the old next steps as of their own review.

INT-02 (forecast scenarios), REL-01 (PDF-first assembly), REL-02 (old release audit) are superseded, not delivered. Their useful audit and release requirements survive in the publication contract and M0/M2/M3 roadmap. Forward monitoring and retrospective tests replace speculative forecasts as the default. No tag or published site/PDF yet.

## Phase II — product and public value

- M0: product foundations and publication evidence boundary.
- M1: discovery and one real, end-to-end vertical slice. Validate the experience before scaling.
- M2: usable public snapshot, selected stories, evidence explorer, portable chart/data exports; launch only after independent quality/rights review and explicit approval.
- M3: immutable publication archive and repeatable vintage updates, comparison and retrospective evaluation.

Details and gates: [product roadmap](docs/PRODUCT_ROADMAP.md). Do not treat the roadmap as a running job or authorization for a future task. No implementation until its issue is explicitly authorized; no new data collection without an approved vintage and chapter scope.

A static, data-driven site hosted from the repository is the initial architecture hypothesis, not a chosen framework. The publication layer uses the integrated data, not duplicated economics. A brief printable summary is secondary; a comprehensive PDF is optional. Maintain one repository, separate evidence and product version identities, and stable archived release links.

## Decision and status ownership

This plan is the stable entry point. Product docs own rationale and acceptance boundaries; issues own live state and decisions; PRs own exact evidence of implementation and review; release manifests own immutable public artifact identity. No duplicate live status spreadsheet or board. The Phase I JSON is a historical work ledger, not the Phase II tracker. A later agent starts from the current base branch, this plan and its authorized issue, not from chat history.
