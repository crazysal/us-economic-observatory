# US Economic Observatory

**Understand why different people experience the same economy differently.** A recurring, evidence-led observatory of the United States: output, population, labor, households, property, resources, trade, fiscal accounts, credit and markets. The inaugural snapshot studies the economy entering 2027; future vintages support as-published comparisons, restatements and retrospective evaluation.

**Research baseline v2026.12 · cutoff December 26, 2026 (Pacific).** Phase I: all twelve chapter packs and composite integration accepted ([#37](https://github.com/crazysal/us-economic-observatory/pull/37)). Phase II begins with product foundations ([#38](https://github.com/crazysal/us-economic-observatory/issues/38)). No final public website, PDF, release tag or independent publication-rights/claim certification yet.

## Explore the evidence

- [Integrated analysis](research/v2026.12/INT-01/README.md): the combined story across production, employment, talent, affordability, investment, resources, trade and fiscal/market conditions.
- [Rolling scorecard](research/v2026.12/INT-01/scorecard.md): 152 selected recurring indicators, with 2019 and 2022–26 anchors and explicit missingness.
- [Selected metric history](data/processed/v2026.12/INT-01/metric_history.csv), [cross relationships](data/processed/v2026.12/INT-01/cross_relationships.csv), [balance sheet](data/processed/v2026.12/INT-01/balance_sheet.csv); [composite charts](figures/v2026.12/INT-01/).
- [Competing hypotheses and monitoring](research/v2026.12/INT-01/hypotheses.csv): supporting and contrary evidence, indicators for later vintages.

For the product discovery and coverage review, see [EXP-01](docs/ECOSYSTEM_RECONCILIATION.md): existing vs external evidence, reuse decisions, publication coverage and next-step design. The accepted research remains separate from the narrow [first publication review](publication/v2026.12/README.md).

The integrated narrative and chapter artifacts are preserved as accepted, including historical draft/review labels. Code replay and committed data access are not independent factual verification or permission to redistribute source-restricted data. See [publication contract](docs/PUBLICATION_CONTRACT.md).

## Application and experience

**WEB-02A:** [Run the React application](web/app/README.md) and read the [software architecture](docs/SOFTWARE_ARCHITECTURE.md). The first cumulative app provides independent indicator discovery, supported period and comparison selection, charts, tables, source inspection and version-pinned shared links; six numerically cleared measures, safe metadata for 152. No public deployment.

The first M1 slice tests why rising pay may not feel like rising purchasing power. [Build and review the standalone interactive preview](web/worker-household/README.md) using the [reviewed evidence boundary](publication/v2026.12/README.md). This is a local prototype, not an authorized public release.

A question-led public experience with progressive depth: snapshot, direct answers, guided visual stories, independent evidence exploration and original research. The repo stays the single source of truth. The first real-data vertical slice ([UX-01/WEB-01](https://github.com/crazysal/us-economic-observatory/pull/44)) tests publishing. [ARCH-01](docs/SEMANTIC_EXPLORATION_CONTRACT.md) specifies the shared investigation recipe, temporal and publication semantics; WEB-02A implements the independent explorer; WEB-02B extends it with editable, shareable multi-measure investigations and selected-evidence exports. The second cross-domain slice follows review. Actual reader tests precede broad expansion. See the [product charter](docs/PRODUCT_CHARTER.md), [experience requirements](docs/EXPERIENCE_SPEC.md), [roadmap](docs/PRODUCT_ROADMAP.md) and [canonical plan](PLAN.md). Track live work in [GitHub issues](https://github.com/crazysal/us-economic-observatory/issues).

Validate the semantic contract against the first publication bundle locally: `python -m tools.check_architecture`. This checks the semantic resolver, not independent factual or rights review.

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
| INT-01 | [Integrated economy-wide assessment](research/v2026.12/INT-01/README.md) · [rolling scorecard](research/v2026.12/INT-01/scorecard.md) | [#37](https://github.com/crazysal/us-economic-observatory/pull/37) |

## Replay accepted evidence

Use Python 3.12.16 (standard library only), from the repo root:

```sh
python -m unittest discover -s tests
python -m tools.replay_release v2026.12 --out build/replay-v2026.12 --export
```

This rebuilds the chapter bundles and charts offline, checks the frozen manifests and committed outputs, and optionally writes chapter-qualified CSVs for local review. Choose a new output directory for each replay. It does not fetch new observations, certify their accuracy, or publish an integrated release. See [tools](tools/README.md) for the export key contract and rights limits.

## Replay integrated evidence

The [integration pack](research/v2026.12/INT-01/README.md) combines all chapter evidence, preserves qualified lineage, resolves exact semantic overlaps, and produces a selected report/dashboard metric history, conceptual balance sheet and hypothesis tests. Generate the complete local master (not a public data redistribution clearance) with:

```sh
python research/v2026.12/INT-01/build.py --out build/int01-new
```

Use a new output directory. The builder verifies the twelve chapter bundles and uses only frozen inputs.

## Repository map

| Path | Purpose |
|---|---|
| [config/](config/) | Frozen run configs, historical Phase I work ledger, discovery catalogs and series header |
| [research/](research/) | Chapter-specific inputs, evidence, findings, build code and manifests |
| [data/processed/](data/processed/) | Frozen normalized input panels, reviewed derived/selected integration tables and CSV headers |
| [data/raw/](data/raw/) | Local, ignored source assets when permitted |
| [figures/](figures/) | Reviewed, standalone chapter and integrated SVG figures |
| [tools/](tools/) · [tests/](tests/) | Shared validation, replay, prospective chart primitives and fixtures |
| [report/](report/) · [releases/](releases/) | Optional portable briefs and immutable approved publication manifests |
| [docs/](docs/) | Product, methodology, workflow and maintenance decisions ([EXP-01](docs/ECOSYSTEM_RECONCILIATION.md), [ARCH-01](docs/SEMANTIC_EXPLORATION_CONTRACT.md) and data coverage crosswalk) |
| [web/app/](web/app/README.md) · [web/content/](web/content/) | Cumulative software and authored content; WEB-01 reference retained separately |
| [publication/](publication/) | Versioned evidence review and field-level exposure decisions; not a new fact store |

## Contribute or continue the project

Start with [AGENTS.md](AGENTS.md) and [PLAN.md](PLAN.md), the assigned issue and relevant linked docs. For product work, feature branches target `dev` after the transition is merged to `main` and dev is synchronized; reviewed milestone checkpoint PRs promote dev to main. See [review and release](docs/REVIEW_AND_RELEASE.md). No public deployment or research refresh follows a merge automatically.

For a new research vintage, read the [runbook](docs/OBSERVATORY_RUNBOOK.md), research protocol, data contract, chapter preflight and the separately approved run config. Keep the original vintage, provenance and chapter packs immutable. Every new work unit requires explicit authorization.

Public repository visibility does not grant data redistribution rights. No repository-wide license or final publication policy has yet been approved; source rights must be respected.
