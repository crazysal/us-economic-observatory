# US Economic Observatory

A recurring, vintage-locked assessment of the United States: output, population, labor, households, property, resources, trade, fiscal accounts, credit and markets. The inaugural snapshot studies the economy entering 2027; later snapshots support as-published comparisons, restatements and retrospective evaluation.

**v2026.12 · cutoff December 26, 2026 (Pacific) · research in progress.** Foundation and all twelve research chapters accepted; ADM-01 merged; INT-01 composite integration in review. See the chapter index and GitHub issues for subsequent work and current authorization. The integrated evidence layer and synthesis are in review; no final dashboard or PDF is published yet. See [midpoint review](docs/MIDPOINT_REVIEW.md) and [work queue](config/backlog.json). [GitHub issues](https://github.com/crazysal/us-economic-observatory/issues) track current authorization and acceptance.

## Evidence completed

| Chapter | Evidence pack | Review / accepted PR |
|---|---|---|
| CH-01 | [Output, national income and productivity](research/v2026.12/CH-01/README.md) | [#23](https://github.com/crazysal/us-economic-observatory/pull/23) |
| CH-02 | [Population, education and international labor](research/v2026.12/CH-02/README.md) | [#24](https://github.com/crazysal/us-economic-observatory/pull/24) |
| CH-03 | [Employment, hiring and payrolls](research/v2026.12/CH-03/README.md) | [#25](https://github.com/crazysal/us-economic-observatory/pull/25) |
| CH-04 | [Household purchasing power and balance sheets](research/v2026.12/CH-04/README.md) | [#26](https://github.com/crazysal/us-economic-observatory/pull/26) |
| CH-05 | [Housing, rents and commercial real estate](research/v2026.12/CH-05/README.md) | [#27](https://github.com/crazysal/us-economic-observatory/pull/27) |
| CH-06 | [Inflation, essential costs and upstream prices](research/v2026.12/CH-06/README.md) | [#30](https://github.com/crazysal/us-economic-observatory/pull/30) |
| CH-07 | [Investment, technology CapEx and production](research/v2026.12/CH-07/README.md) | [#31](https://github.com/crazysal/us-economic-observatory/pull/31) |
| CH-08 | [Energy, grid, household utilities and physical resources](research/v2026.12/CH-08/README.md) | [#32](https://github.com/crazysal/us-economic-observatory/pull/32) |
| CH-09 | [Raw materials, trade and realized tariffs](research/v2026.12/CH-09/README.md) | [#33](https://github.com/crazysal/us-economic-observatory/pull/33) |
| CH-10 | [Interest rates, banking and credit](research/v2026.12/CH-10/README.md) | [#34](https://github.com/crazysal/us-economic-observatory/pull/34) |
| CH-11 | [Federal fiscal standing and external spending](research/v2026.12/CH-11/README.md) | [#35](https://github.com/crazysal/us-economic-observatory/pull/35) |
| CH-12 | [Markets, international accounts and competitiveness](research/v2026.12/CH-12/README.md) | [#36](https://github.com/crazysal/us-economic-observatory/pull/36) |
| INT-01 | [Integrated economy-wide assessment](research/v2026.12/INT-01/README.md) · [rolling scorecard](research/v2026.12/INT-01/scorecard.md) | [Issue #17](https://github.com/crazysal/us-economic-observatory/issues/17) |

## Replay accepted evidence

Use Python 3.12.16 (standard library only), from the repo root:

```sh
python -m unittest discover -s tests
python -m tools.replay_release v2026.12 --out build/replay-v2026.12 --export
```

This rebuilds the chapter bundles and charts offline, checks the frozen manifests and committed outputs, and optionally writes chapter-qualified CSVs for local review. Choose a new output directory for each replay. It does not fetch new observations, certify their accuracy, or publish an integrated release. See [tools](tools/README.md) for the export key contract and rights limits.

## Integrated evidence (draft)

The [integration pack](research/v2026.12/INT-01/README.md) combines all chapter evidence, preserves qualified lineage, resolves exact semantic overlaps, and produces a selected report/dashboard metric history, conceptual balance sheet and hypothesis tests. Generate the complete local master (not a public data redistribution clearance) with:

```sh
python research/v2026.12/INT-01/build.py --out build/int01-new
```

Use a new output directory. The builder verifies the twelve chapter bundles and uses only frozen inputs.

## Repository map

| Path | Purpose |
|---|---|
| [config/](config/) | Run configs, backlog, discovery catalogs and series header |
| [research/](research/) | Chapter-specific inputs, evidence, findings, build code and manifests |
| [data/processed/](data/processed/) | Frozen normalized input panels, reviewed derived tables and CSV headers |
| [data/raw/](data/raw/) | Local, ignored source assets when permitted |
| [figures/](figures/) | Reviewed, standalone SVG figures |
| [tools/](tools/) · [tests/](tests/) | Shared validation, replay, prospective chart primitives and fixtures |
| [report/](report/) · [releases/](releases/) | Reserved for release assembly and approved manifests |
| [docs/](docs/) | Methodology, workflow and maintenance decisions |

## Working on the next vintage or chapter

Read [AGENTS.md](AGENTS.md), [PLAN.md](PLAN.md), the [research protocol](docs/RESEARCH_PROTOCOL.md), [data contract](docs/DATA_CONTRACT.md), [chapter preflight](docs/CHAPTER_PREFLIGHT.md), [runbook](docs/OBSERVATORY_RUNBOOK.md), [review process](docs/REVIEW_AND_RELEASE.md) and the approved [run config](config/runs/v2026.12.json). Each new unit requires explicit authorization. Preserve the immutable cutoff, existing chapter packs and provenance.

Public repository visibility does not grant data redistribution rights. No repository-wide license or final publication policy has been approved; source rights must be respected.
