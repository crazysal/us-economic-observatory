# Product roadmap

The Phase I research/acquisition and integration baseline is accepted at [PR #37](https://github.com/crazysal/us-economic-observatory/pull/37). This roadmap replaces the original sequential INT-02 → REL-01 → REL-02 plan. It is outcome-based; do not open or implement every future item now.

## Milestones and gates

| Milestone | Desired outcome | Work and acceptance |
|---|---|---|
| M0 · Product foundation | Clear product scope and trustworthy input boundary | PROD-00 transition ([#38](https://github.com/crazysal/us-economic-observatory/issues/38)); PUB-01 evidence/rights audit and stable publication-safe interface ([#40](https://github.com/crazysal/us-economic-observatory/issues/40)). Gate: maintainer accepts transition, dev synchronized, first-slice candidate claims/rights reviewed or blocked with disposition; interface boundary accepted. |
| M1 · Experience prototype | Validated question-led and independent evidence exploration across different story types | UX-01/WEB-01 ([#39](https://github.com/crazysal/us-economic-observatory/issues/39), [#44](https://github.com/crazysal/us-economic-observatory/pull/44)) first publishing prototype; EXP-01 ([#45](https://github.com/crazysal/us-economic-observatory/issues/45)) reconciliation; ARCH-01 ([#47](https://github.com/crazysal/us-economic-observatory/issues/47)), WEB-02 and WEB-03 scoped sequentially below. Gate: users can understand a story, discover evidence independently, select supported periods and inspect contrary evidence/source and status; two distinct slices reuse the evidence/interface; maintainer and small reader trial, rendered accessibility/build/rights checks. |
| M2 · MVP and public publication | Usable, accessible observatory | Expand only validated patterns: orientation/snapshot; selected story paths and perspectives; explorer and CSV/JSON exports; shareable charts, citation links, concise portable briefing if useful; public README, accessibility, performance, source/claim/rights and reproducibility audit; static deployment if selected. Gate: end-to-end independent material claim/build/rights/UX review, unresolved material defects blocked, explicit maintainer approval for main checkpoint and deployment/publication. |
| M3 · Longitudinal observatory | Sustainable archived evidence and software | Immutable inaugural v2026.12 manifest and release archive (freeze with first public release; never delay archival solely for M3), independent software version; stable old URLs; new approved vintage run rehearsed/parameterized as needed; revision/restatement comparison, forward monitoring and retrospective review. Gate: reproducible release and historical isolation verified, repeat update cost understood, review feedback; next run requires maintainer approval. |

## M1 sequence after first prototype

The maintainer's review of the first MVP identified meaningful gaps: fixed baseline choices are unexplained; independent navigation remains limited to the story's small preselected set; users cannot tell whether absent granularity is a research, comparison or publication constraint. [EXP-01](ECOSYSTEM_RECONCILIATION.md) captures the internal and external reconnaissance, reuse choices and product hypothesis. No automatic transition from one item to another.

| Work unit / dependency | Deliverable and acceptance focus | Exclusions |
|---|---|---|
| EXP-01 · UX-01 prototype observed, PUB-01 accepted | Review actual inventory and coverage/rights boundaries; map external categories and targeted candidate sources; reconcile canonical docs and next steps. | New data, UI, stack selection, clearance changes. |
| ARCH-01 · EXP-01 / prototype integrated | [Semantic exploration contract](SEMANTIC_EXPLORATION_CONTRACT.md), multi-temporal model and versioned investigation recipes; local conformance against actual reviewed fields/statuses and mixed periods, future external adapter boundary. Long-term sharing/curation vision in charter. | Full engine, new operators/clearance, database/services, external data, frontend, social accounts/feed/payments. |
| WEB-02A · ARCH-01 accepted | [Software architecture](SOFTWARE_ARCHITECTURE.md) and first cumulative app: independent discovery, single-measure eligible period/anchor selection, chart/table/source and shareable recipe. [#49](https://github.com/crazysal/us-economic-observatory/issues/49). Desktop/mobile/keyboard checks. | No new numeric clearance, backend, user accounts or deploy. |
| WEB-02B · WEB-02A accepted | Reuse app components/provider for add/remove/replace measures, compatible independent time windows, curated recipes, related/counterpoint route, CSV/JSON export. Targeted PUB review only if needed. | Unreviewed values, arbitrary transformations, automated inference. |
| WEB-03 · WEB-02 reviewed and sufficient evidence cleared | Second distinct end-to-end story, candidate investment vs employment and physical demand; reuse same semantic and publication interface and chart patterns. Show counterpoints, differing universes, periods and source. Reuse the app renderer; extend chart types only where needed. | Broad dashboard, speculative AI attribution, collecting all alternatives. |
| M1 reader review · two slices ready | Observe small diverse reader trial: direct answer comprehension, unprompted concept discovery, baseline sensitivity and scope, source verification, status and safe exports. Decide continue/change/defer. Record defects and maintenance/build results. | Claims of validated UX without reader trial or browser checks; automatic public deployment. |

M0 acceptance and promotion are distinct; #42 merged, and #44 / #46 were consolidated into dev with maintainer authorization. [#43](https://github.com/crazysal/us-economic-observatory/pull/43) is held for re-scoping because dev now contains M1 work. Check current state and explicit authorization before any promotion. No public release.

## Workstream responsibilities

These are responsibility lenses, not separate teams or repos: product prioritization/outcomes; UX information hierarchy/accessibility; research/editorial accuracy and balanced claims; data engineering interface, vintage and rights; frontend reusable interaction; quality numerical, accessibility and regression checks; publication deployment, citations and portable artifacts. Author a bounded issue/PR spanning a vertical slice when useful. Parallel work only when explicitly authorized with stable interfaces and nonoverlapping paths.

## Tracking and decisions

- Live work: [GitHub issues](https://github.com/crazysal/us-economic-observatory/issues) and PRs via the available GitHub connector. Markdown owns canonical roadmap, principles and gates; no duplicated live status tables. Future work in this roadmap is not an active issue or authorization. Create only the next reviewable tasks. GitHub Projects/Issues/milestones could later provide richer views, but no Projects setup or board dependencies now; use issue titles/IDs and M0–M3 milestones in this doc/body (not assumed created GitHub Milestones).
- A work item records stable ID (e.g. PUB-01), workstream, milestone, priority (P0 blocker/P1 core/P2 later), scope, dependencies, intended user outcome, non-goals, validation and review. Research work retains release/task pair. Prefer existing labels when useful, no taxonomic proliferation.
- Lifecycle: backlog/HOLD → ready only after maintainer authorizes → in progress on scoped branch → draft PR/in review → accepted/merged and issue closed. Blockers/resolution in the issue, not chat-only. For a new feature include meaningful acceptance tests; e.g. reader can switch baseline without losing units, or trace a numerical claim to its precise source. Distinguish release approval from merge approval.
- Keep work-in-progress small, preferably one active vertical slice; review at actual checkpoints. PR demonstrates artifact/UX preview, commands and caveats. Re-prioritize based on real user value, not chart count or pressure to ship all research.
- Git workflow: see [review and release](REVIEW_AND_RELEASE.md). The PROD-00 transition was the last admin-to-main handoff; product work uses dev. Start only the authorized work unit after its prerequisites (except independent discovery explicitly authorized while a prototype is under review). No branch promotion or external publishing merely because a PR merged.

## Superseded commitments and forward monitoring

| Previous backlog | Replacement |
|---|---|
| [INT-02 #18](https://github.com/crazysal/us-economic-observatory/issues/18) forecast scenarios | Optional conditional analysis only if demonstrable value and separately approved. Monitor original hypotheses and future measurements instead. |
| [REL-01 #19](https://github.com/crazysal/us-economic-observatory/issues/19) PDF-first assembly | M1/M2 evidence-backed experience, data and chart exports, optional short print briefing; full PDF optional. |
| [REL-02 #20](https://github.com/crazysal/us-economic-observatory/issues/20) final audit | PUB-01 evidence/rights boundary, M2 independent material claim/UX/build/rights audit and approval, M2/M3 immutable manifest/release checks. No waived audit. |

Retain the [12 integrated hypothesis checks](../research/v2026.12/INT-01/hypotheses.csv) as monitoring candidates. On each authorized later vintage ask: do reduced new student intakes translate to OPT stock changes? do selected payrolls and capital investment converge? does investment yield operating cash flow/productivity? does commercial electricity load continue outpacing other sectors? do income, prices or rates improve affordability? does interest consume more receipts? does the external position change relative to GDP? Check contrary indicators and period/definition changes; do not claim linked cohorts, causal attribution or future magnitudes. Document signal, original evidence/vintage, comparable newer observation, disposition and limitations. Distinguish as-published vs restated, no hindsight rewrite, no fabricated probabilities or routine forecast deliverable. See [runbook](OBSERVATORY_RUNBOOK.md).

## Review rhythm

After each slice, decide continue/change/defer based on observed task success and implementation quality. At each milestone, review scope, performance, evidence and maintainability and re-plan only the next tranche. Defer extra features by default. The primary goal is an experience that makes a useful relationship clear quickly and provides optional intellectual depth; the repository remains the public evidence backbone.
