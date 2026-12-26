# US Economic Observatory

A recurring, versioned, reproducible public economic observatory: output, populations, employment, households, real estate, resources, trade, fiscal standing, banking, and markets. The inaugural snapshot studies the U.S. entering 2027. Later quarterly, annual or on-demand releases reuse the same series, definitions, evidence contracts and build pipeline; compare them without overwriting prior snapshots.

**Status: administrative bootstrap. Research execution is on HOLD pending maintainer approval.** No empirical findings or validated data are included in this bootstrap.

## Start here
- [AGENTS.md](AGENTS.md) — binding agent workflow and evidence standards.
- [PLAN.md](PLAN.md) — scope, sequence, work packages, dependencies and acceptance gates.
- [Research protocol](docs/RESEARCH_PROTOCOL.md) — methodological rules.
- [Data contract](docs/DATA_CONTRACT.md) — schemas, provenance and reproducibility.
- [Review and release process](docs/REVIEW_AND_RELEASE.md) — branch, issue, PR and publication process.
- [Recurring observatory / vintage runbook](docs/OBSERVATORY_RUNBOOK.md) — repeatable runs, immutable releases, revision attribution and retrospective comparisons.
- [Initial run configuration](config/runs/v2026.12.json) — cutoff, anchors, and explicit HOLD.
- [Machine-readable backlog](config/backlog.json) — stable task keys. GitHub issues track execution once seeded.

## Repository map
| Path | Purpose |
|---|---|
| config/ | Shared contracts, work packages and per-vintage run configurations |
| releases/ | Immutable release manifests, versions and references to checksummed deliverables |
| data/raw/ | Source snapshots or authorized retrieval manifests (no secrets; large or restricted sources remain external) |
| data/processed/ | Validated observations; no hand-entered unsupported figures |
| research/ | Chapter evidence, methods, results, claim ledgers |
| figures/ | Reproducible figures and manifests |
| report/ | PDF source, release assets and build manifest |
| tests/ | Validation tests |
| tools/ | Administrative and later reproducibility tools |
| docs/ | Standards and decisions |

## Deliverables (future, not initiated)
1. Master dataset (raw provenance + normalized observations).
2. Twelve chapter evidence packs and a consolidated dashboard.
3. Cross-sector analyses, conditional scenarios, and comprehensive cited PDF.
4. Reproducible build and source/claim register.
5. A vintage-to-vintage comparison pack and retrospective evaluation on subsequent releases (as-published and restated, with revisions separately attributed).

Public materials must be free of personal context, credentials, proprietary data and unlicensed redistribution. No license is selected in this bootstrap; choose a license and publication policy explicitly before distributing derived packages. Public repository visibility does not waive source licenses.
