# Observatory tools

Python version: [3.12.16](../.python-version), standard library only.

- vintage.py: shared FND-02 contract, stage/verify and same-chapter vintage comparison. Existing implementation and snapshot hashes are frozen.
- replay_release.py: offline orchestration of committed chapter builders, manifest verification, byte comparisons, local exports and structural inventory.
- charting.py: shared SVG line/bar primitives for new chapters, adapted from CH-05 without changing any accepted chart.
- check_bootstrap.py and check_fnd01.py: retired phase-specific checks. Their original implementations and validation results remain in Git history; they are not current tests.

## Replay

From the repo root:

```sh
python -m unittest discover -s tests
python -m tools.replay_release v2026.12 --out build/replay-v2026.12 --export
```

Use a fresh output directory. All chapter builders with committed bundle manifests are replayed. Inputs are the frozen repo contents (no network). The tool compares manifests, committed ledger files, derived tables and SVG inventory/bytes; frozen source panels are inputs. It verifies normalized observation checksums through each manifest. Generated-only tables remain in the replay directory. If a check fails, the command fails and leaves working files for diagnosis; no complete inventory is written.

## Local export contract

The --export option writes five CSVs (series, sources, observations, transforms, claims) and the parent inventory.json records coverage, status, rights and exact-key overlaps. Every table contains release_id and chapter; all local keys are scoped by both. Join observations to series using (release_id, chapter, series_id, definition_version), and to sources using (release_id, chapter, source_id). Claims/transforms use semicolon-delimited references **within the same run and chapter**. Preserve blank missing values; never zero-fill or collapse duplicate IDs across chapters. The inventory's exact-key overlap test is not a semantic geography crosswalk.

These are **local review exports**, not a deduplicated master panel or public distribution clearance. They preserve source redistribution flags; review source rights and exclude/reconcile restricted material appropriately before publication. Wide derived CSVs and chart-specific indicators are not automatically imported into the normalized observation export. The product, chart exports and any portable briefing consume the accepted INT-01 layer via a publication-safe adapter, after PUB-01 and the publication audit; never independently recalculate economics. See [publication contract](../docs/PUBLICATION_CONTRACT.md).

New charts may import from tools.charting import Figure, COLORS after adding the repo root to Python's module path as existing builders do. Chapter code supplies series, titles, units, source footnotes and labels; shared primitives do not enforce financial or statistical definitions.

## Composite integration

Full offline rebuild from frozen inputs (no network):

```sh
python research/v2026.12/INT-01/test_integration.py
python research/v2026.12/INT-01/build.py --out build/int01-new
```

The integrated builder replays verified chapter evidence by default (use a new output directory). The selected history, relationships, balance sheet, scorecard and figures are committed, while full master and qualified source catalogs regenerate locally. [Integration pack](../research/v2026.12/INT-01/README.md) documents identity and provenance. Publication is a separate rights/claims gate.

## ARCH-01 conformance (local, no new publication)

`python -m tools.check_architecture` resolves the [investigation fixtures](../docs/arch-01/investigations.v1.json) against the existing v1 publication adapter and local inventory/review status. It exercises exact selection, accepted frozen comparisons, mixed-period alignment, unavailable and unreviewed/blocked cases. It reports statuses only, writes no bundle, executes no new economic calculation and is not a public runtime. See [semantic exploration contract](../docs/SEMANTIC_EXPLORATION_CONTRACT.md).
