# Review, Git workflow and release

## Task lifecycle and ownership

Backlog/HOLD → explicit maintainer approval and dependencies accepted → one scoped branch → draft PR/in review → fixes/review → maintainer merge → close accepted issue. A blocked task records its dependencies/reason; no implicit authorization from issue creation. A superseded issue may close as not planned, with replacement/rationale. Product issues track user outcome, workstream, milestone, priority, scope/non-goals, dependencies and acceptance tests; research uses release/task IDs and evidence-specific gates. Markdown explains durable decisions, GitHub issues/PRs track live execution; no extra project system. Use existing labels when helpful. Keep authorized work-in-progress small.

## Git flow (transition checkpoint)

PROD-00 was the last administrative PR directly targeting main; dev was created from the accepted Phase I main commit [150822e](https://github.com/crazysal/us-economic-observatory/commit/150822e383e9f5ad37d8a1da478ac59824dc7d7f) and synchronized for Phase II. Work packages start from current accepted dev, with separate review and milestone promotion. Capture and verify remote base before starting.

| Branch | Purpose |
|---|---|
| `main` | Reviewed major checkpoints and release-ready state; not necessarily already publicly deployed. |
| `dev` | Shared accepted development integration line; features reviewed here. |
| `feature/<task-id>-<slug>` | Scoped product change from current dev (e.g. feature/ux-01-discovery). |
| `task/<release-id>/<task-id>-<slug>` | Future approved research from current dev; distinct issue per vintage. |
| `admin/<task-id>-<slug>`, `infra/<task-id>-<slug>`, `fix/<task-id>-<slug>` | Scoped documentation/reconciliation, infrastructure or correction work from dev. |

- Read/fetch current remote head and issue before work. Work from exact current base; no direct commits to shared branches. PRs target dev; squash merge a bounded feature PR only after maintainer authorizes exact reviewed head. Do not start dependent work before its gate. Do not reuse a merged feature branch. After merge, verify its current head matches the merged PR and that no open PR depends on it, then delete the completed branch where authorized. Keep main/dev; protect them before enabling automatic branch deletion (connector cannot manage deletion/settings). During M1 do not promote dev until the whole milestone is accepted.
- At M0/M1/M2/M3 checkpoint, open a reviewed **dev → main** promotion PR, summarize constituent work and run applicable full checks. Use a normal merge commit (or a true fast-forward where supported), not a squash/rebase of the shared dev history: dev and main keep common ancestry, avoiding replay of past milestones. After promotion, fast-forward dev to main if possible; if dev or main advanced, integrate main into dev via a reviewed sync PR and resolve conflicts. No reset/force of either shared branch.
- If a feature base is stale, rebase only unpublished local work; for published work use non-destructive base integration or a fresh branch from current dev with the changes reapplied and PR updated/reopened only with review context. Never force-push or overwrite another agent's work. Use GitHub MCP branch, commit/tree, PR and issue operations when available; verify branch/base/head and tree, use expected-head/lease checks, and stop on mismatch. Don't invent unsupported Git operations.
- If a necessary main-only hotfix is approved, make a scoped PR from main, then reconcile to dev before next work/checkpoint. No parallel overlapping changes.
- PR titles include task ID and outcome, body links issue and scope, dependency, source/claim/UX changes, validation, caveats and decisions. Ordinary merge approval is not approval to tag, deploy, or begin successor work.
- Branch protection/rulesets requiring review and applicable checks, preventing force/delete/bypass are desirable if the maintainer configures them. This doc establishes procedural rules, not a claim settings are enabled. Connector does not manage a separate Projects board.

## Acceptance

Research: original source and data rights, cutoff, definition/unit/period/status, traceable observation/claim/source, reproducible transformations, figure/table and narrative consistency, uncertainty/counterevidence, material limitations. Shared contracts need explicit review; no unrelated changes. Full offline replay before integration, release or shared infrastructure/evidence changes. Distinguish reproducibility from independent claim verification.

Product: satisfy issue-level reader outcomes with real evidence; review rendered desktop/mobile journeys, source deep links, labels/periods/units and missingness, accessibility and meaningful behavioral/functional/build checks. Publication adapter and rights gate apply to all exposed data. Keep code modular as earned, no duplicate calculations or source-of-truth content. Attach working previews/screenshots where relevant. Admin: verify accurate status, links, scope, preserved artifacts and targeted checks. Record substantive design rationale, decisions, source/coverage limits and next steps in relevant canonical docs so fresh-session agents can continue without chat context; do not add duplicate status systems. All: exact commands/results, omissions and blockers; author cannot self-approve; maintainer explicitly accepts after review.

## Release discipline

Evidence and product versions are separate. Follow [publication contract](PUBLICATION_CONTRACT.md) and [runbook](OBSERVATORY_RUNBOOK.md). Original REL-01/02 superseded, not waived: PUB-01 evidence/rights boundary, M2 material claim/UX/build audit and explicit launch approval, M2/M3 frozen manifest. Only eligible artifacts are published. Record research ID/cutoff, code commit/tag, software version/build, toolchain, source/observation/claim registers, limitations/rights and checksums. Tags/manifests immutable; correction patch with original cutoff links original plus rationale. New cutoff/new data = a new approved vintage. A site/UI improvement is not a new evidence vintage. No automatic public deployment from dev or draft PRs; main promotion is not automatically publication authorization. No final release until independently audited and approved.
