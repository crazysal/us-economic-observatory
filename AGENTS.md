# AGENTS.md — US Economic Observatory

## Authority and scope
- Read this file, PLAN.md, docs/RESEARCH_PROTOCOL.md, docs/DATA_CONTRACT.md, docs/REVIEW_AND_RELEASE.md, and the assigned GitHub issue before changing anything.
- Follow the maintainer's current instruction. The initial administrative release has an explicit HOLD: no research, data fetching, metric calculation, chapter drafting, scenario forecasting or report generation until the maintainer authorizes execution.
- One work package per branch and PR. Identify the release/run ID as well as the task ID; on later cycles use the run-specific issue rather than reopening a historical issue. Never push research directly to main; do not auto-merge, force-push or approve your own work. Do not close issues until accepted changes merge.
- Do not expand scope silently, implement unrelated features, or start dependent work before its gate passes. Raise blockers and proposed decisions in the issue. No claims of execution or verification without artifacts.

## Evidence and analytical integrity
- Politics-free framing: quantify outcomes; include relevant enacted/proposed policy only as factual, dated explanatory context. Do not presume a preferred conclusion, imply causation from correlations, or select evidence to support a thesis.
- Prefer the original publisher (BEA, BLS, Census, Treasury, CBO, Fed, FDIC, EIA, USGS, USITC, USCIS, DOL, IIE, SEC filings). Secondary sources are labeled and triangulated when possible.
- Every numerical claim must be traceable to a source ID and series/filing/table identifier, retrieval timestamp, release/vintage date, observation period, geography, unit, and transformation. Use direct source URLs. Record methodology and revisions.
- Never mix stocks and flows, calendar/fiscal/academic years, nominal and real, seasonally adjusted and unadjusted, price and total returns, geography, or differing CapEx accounting definitions without explicit reconciliation.
- No extrapolated values presented as observations. Preserve missingness; forecasts, preliminary figures, revisions and illustrative values have explicit statuses.
- Verify all material claims independently and audit prior chat claims rather than treating them as facts. Include contrary findings, limitations, uncertainty, and alternative explanations.
- Use scripts for transforms and figures. Keep raw inputs immutable; record hashes when snapshots are permitted. Track versions and command output sufficient for reproducibility.
- Chapter-owned preflight resolves the discovery catalog to exact atomic series, rights, coverage and vintage evidence; get maintainer review before acquiring real observations. Use the shared FND-02 contract, not a new ingestion framework per chapter. Test actual validation and transformation behavior with meaningful fixtures; do not equate hardcoded arithmetic over transcribed numbers with independent source or software validation.

## Public-repository hygiene
- Never commit credentials, access tokens, private context, personal datasets, internal employer data, third-party proprietary materials, or raw files with unclear redistribution rights. Use official public data and license-compliant manifests.
- Keep large raw downloads and build artifacts external or ignored; commit checksums/retrieval instructions where appropriate. Never commit a file just because it is available.
- Initial research cutoff for release v2026.12: 2026-12-26 (America/Los_Angeles). Each new run has its own approved config/runs/<release_id>.json and explicit cutoff. Use only data releases available by that cutoff. Never overwrite a published vintage; later revisions belong to a new release, or a documented correction patch with the same cutoff. Retrieval may occur later but point-in-time availability must be documented. Read docs/OBSERVATORY_RUNBOOK.md before any run. Preserve initial 2019/2022 anchors alongside rolling windows; compare as-published and restated views separately.

## PR definition of done
- Link the issue and exact task key, list scope and dependencies, test/validation commands and results, source/claim changes, missing data, decisions, and outstanding caveats.
- Attach a reproducible evidence pack; numeric tables reconcile and charts match data; no unsupported precision or unlabeled forecasting.
- No self-approval or automatic merges. Maintainer reviews and accepts or requests changes. Unresolved material issues block publication.
