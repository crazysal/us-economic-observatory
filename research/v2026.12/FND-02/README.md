# FND-02 — reusable local vintage foundation

Run v2026.12 · [Issue #4](https://github.com/crazysal/us-economic-observatory/issues/4) · Parent: FND-01 [PR #21](https://github.com/crazysal/us-economic-observatory/pull/21), merged f8dedbae. Maintainer authorization: FND-02 infrastructure only on 2026-12-26.

## Deliverables
- [Chapter preflight and bundle interface](../../../docs/CHAPTER_PREFLIGHT.md): localized resolution, evidence and approval boundary.
- [Local vintage tool](../../../tools/vintage.py): validation, frozen local staging, manifest verification, as-published/restated comparison, complete-window transform.
- [Behavioral tests](../../../tests/test_vintage.py) and [synthetic fixtures](../../../tests/fixtures/build_vintages.py): positive replay plus rejection paths.
- [Versioned data contract](../../../docs/DATA_CONTRACT.md): source availability instant/evidence, scale, transform lineage and selected observation uniqueness. Header-only template updates. Python version pinned in .python-version; no dependency installs.
- [Validation transcript](validation.txt): test and CLI replay outputs.

## Decision and limitations
No external source adapter, economics report, production ingestion authorization or actual observation dataset. All discovery selectors remain chapter review work. Only synthetic fixtures exercised; real bundle validation enforces approval flags but cannot authenticate human approval or source evidence. The local snapshot format rejects overwrites and detects accidental corruption; not WORM or a signed publication. Only simple fully covered compatible period windows and absolute vintage deltas are generic; more complex transforms are chapter-specific. Existing FND-01 audit checks are historical and not the model for future tests. No self-review, merge, tag or automatic work launch.

The reviewer should approve the preflight/interface and decide when to authorize G1 and chapter wave. The initial run and backlog remain HOLD.
