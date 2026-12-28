# Recurring observatory and historical vintages

This is repeatable research infrastructure, not a one-off report. The accepted inaugural v2026.12 research vintage is the baseline; the public release remains pending under the [publication contract](PUBLICATION_CONTRACT.md). Subsequent quarterly, annual, or on-demand runs reuse shared source definitions, ingestion/validation code, schemas, transforms, charts, and release workflow. No live schedule or autonomous execution is authorized until the maintainer chooses and approves it.

## Run identity
- Stable release ID: vYYYY.MM (e.g. v2026.12; future examples v2027.03, v2027.06). One release per label; correction suffix .N (e.g. v2026.12.1) keeps the original cutoff. A different cutoff is a distinct vintage; choose a distinct month label or documented distinct ID if multiple snapshots are needed in a month.
- A run config in config/runs/<release_id>.json records cutoff date/timezone, previous release, comparison anchors, methodology version, scope, gate and requested comparison policy. Actual data cutoff is the configured instant, not just label.
- Source vintage (publisher release/revision) is separate from observation period, retrieval time, run ID and published release date. Fetching after cutoff is permitted solely when historical availability by cutoff is provable.
- Share versioned stable series definitions and transforms; never overwrite a published release. Record definition changes, superseded series, breakpoints and bridge methods.
- Work ID is release_id/task_id (e.g. v2026.12/CH-05). Infra maintenance tasks may be global. New cycles get fresh issue IDs; retain historical PRs and issues.

## Repeatable cycle
1. Maintainer authorizes a run, cutoff and scope; copy the config template, leave HOLD until explicitly released. Do not auto-launch tasks or create a schedule from this document.
2. Preflight: each chapter owns its localized exact atomic definitions, source availability, rights, revision strategy and data adapters, following [chapter preflight](CHAPTER_PREFLIGHT.md). Review preflight before collection on the chapter PR; separate shared schema changes into foundation issues. The discovery catalog alone never authorizes collection.
3. Ingest only observations available by cutoff. Preserve raw immutable publisher snapshots (or licensed manifests/checksums). Every run has its own source, observation and claim fragments and reproducible validation logs. Use the FND-02 local bundle validator and no-overwrite staging interface. Staged manifest is not the final publication manifest.
4. Validate and compute standard rolling metrics and charts. Reuse approved chapter code; provide incremental analysis and dedicated issue/PR per work package. Keep per-run outputs in separate paths. Do not rewrite prior findings.
5. Integrate and compare against prior approved release(s), fixed anchors 2019/2022, matched periods and rolling windows. Independently review changes, discrepancies and historical revisions.
6. Generate the rights-reviewed publication dataset, story/chart artifacts and evidence/claim manifest from one shared layer. Reuse established experience for new vintages; optional portable briefing from the same content. Independent publication audit and explicit maintainer approval precede tagging/deployment. Save checksummed references and immutable release manifest; no mutable links to private data.
7. A later 2028 retrospective may compare the December 2026 snapshot with contemporaneous 2027/2028 snapshots and current restated history, without treating later revisions as facts known in 2026.

## What works now versus later

The accepted v2026.12 packs can be replayed offline with the pinned Python interpreter; see [tools](../tools/README.md). Their builders still contain vintage-specific input paths, dates and manual acquisition recipes; replay is not an automatic refresh. For new cycles, parameterize the release/input/output paths and approved date windows when a second actual vintage requires them. Reuse provider-specific acquisition where justified, keep conditionally missing vintages explicit, and never regenerate an old published pack under newer code without identifying a restatement.

## Comparison modes (must remain separate)
**As-published:** read each approved release's frozen observations and published conclusions. Compare what we knew at each cutoff, with matching periods or explicitly differing latest periods. If an older publication is missing, mark unavailable; do not substitute current numbers.
**Restated:** use a new, identified vintage to compute both historical and new periods with one comparable definition. Label revisions and method differences. Never overwrite the original as-published view.
**Attribution:** where same numeric unit/definition and periods are comparable, decompose the observed change: new-period value in later vintage minus old-period value in early vintage = (new-period minus old-period, both later vintage) + (old-period later vintage minus old-period early vintage). Flag incompatible definitions or missing bridge as noncomparable. For nonlinear ratios/indexes, recompute consistently or document decomposition limits.
**Monitoring / retrospective review:** preserve original hypothesis, supporting and contrary evidence, measurement window and falsifier/monitoring indicator. Evaluate in subsequent vintages against comparable realized observations; document gaps, revisions and alternative explanations. Routine speculative forecasts are superseded. If a conditional scenario was separately authorized, freeze its assumptions and falsifiers and evaluate without rewriting them or confusing with observations. See [roadmap](PRODUCT_ROADMAP.md).

## Minimum frozen manifest
release_id, cutoff, previous release, release date, Git commit/tag, schema/series definition versions, toolchain lock hash, source snapshot IDs and hashes or immutable evidence locators, transformation versions, validation results, artifact names/locations/checksums, known missing/late/changed series, approval record, comparison-mode and methodology notes. Large artifacts can live in GitHub Releases or authorized storage; commit manifests and small licensed artifacts only. No final manifest exists until the public release gate (M2/M3) is accepted under the publication contract.

## Cadence
Quarterly refresh is the proposed default, annual deep review, with on-demand runs when useful. The maintainer chooses dates and authorizes each release. We do not claim that every source updates quarterly: annual series carry last released value with age and status rather than invented interpolation.
