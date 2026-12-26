# Review and release

## Task lifecycle
Backlog (held) → approved ready → branch/PR in progress → draft PR → ready for review → requested changes/reviewed → maintainer merge → issue closed. Blocked tasks retain reason and dependency. No work on held tasks. Do not auto-assign or start jobs from issue creation.

## Branch and commit conventions
- Default branch main; bootstrap branch admin/bootstrap.
- Subsequent branches: task/<release-id>/<task-id-lowercase>-<short-slug> (project-wide infrastructure tasks may use infra/<task-id>-<slug>). Preserve per-run issue identities.
- PR titles: [TASK-ID] short outcome. PR body links the associated issue and includes scope, dependencies, sources, validation evidence, limitations and decision requests.
- Keep changes minimal and reviewable. If more than one task is needed, request follow-up issues. No force-push, no direct main commits for research, no unreviewed merges.
- Use squash merge by maintainer if appropriate. A separate reviewer verifies source definitions, calculations and claims; author cannot self-certify acceptance.
- Repository settings to configure manually if available: main branch protection/ruleset requiring PR reviews and status checks once implemented; disable force-push and branch deletion; restrict bypass. If unavailable, procedural review still applies.

## Acceptance gate
- Source priority and data rights passed; cutoff respected; all values traceable to original series and vintages.
- Transformations reproducible, data sanity checks passing, missing values/revisions explicitly documented. Visuals reconcile to the data.
- Claims reviewed with counterexamples and uncertainties; no unsupported causal inference, unverified figures, or political rhetoric.
- Shared contracts changed only with explicit review; no unrelated paths changed.
- Attach exact commands, relevant outputs and blockers. For admin PRs verify structure, unchanged accepted research artifacts and replay where relevant; do not imply a reproducibility check independently revalidates publisher data.

## Release discipline
Tag only after G4 and explicit maintainer approval. Record git commit, toolchain lock, cutoff, source/observation/claim register versions, verification notes and checksums. Do not publish report drafts as final. Subsequent quarterly/on-demand updates use a new cutoff/vintage rather than changing historical releases in place. Keep prior Git tags and manifests immutable; a correction uses a new patch ID linked to the superseded release, with an explanation. See OBSERVATORY_RUNBOOK.md for as-published and restated comparison requirements.
