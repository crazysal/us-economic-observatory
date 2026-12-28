# Worker and household story — first M1 slice (UX-01)

A local experience prototype for the question **Why doesn't a bigger paycheck always feel bigger?** It is not an all-economy dashboard, a public release, or proof of reader comprehension. It deliberately narrows the original GDP-versus-experience question to the wages, prices, housing prices and household income numbers cleared in [PUB-01](../../publication/v2026.12/README.md).

## Preview

From the repository root (Python 3.12, standard library only):

```sh
python -m tools.build_publication v2026.12 --out build/publication/v2026.12
python -m unittest discover -s tests
node --check web/worker-household/app.js  # optional JS syntax check when Node is installed
```

Open **build/publication/v2026.12/index.html** in a browser. The standalone HTML embeds its stylesheet, application script and reviewed JSON; no local server, package install, network or login is required. Original-source links open the agency websites when connected. The parallel worker-household.json is the exact same data contract for downstream use. Both are generated/ignored, not new committed numeric stores.

## Experience decisions

| Depth / reader task | Prototype |
|---|---|
| Orientation and direct answer | One question; latest real hourly pay change; nominal, price and real comparisons |
| Guided exploration | Latest November year-over-year comparison, grocery prices, separately dated house prices, contrary household income result |
| Independent exploration | Shared 2019/2022 baseline; six indicators, actual period and values, eligible comparisons, explicit withholding/missing states, CSV and JSON exports |
| Verification | Original publishers, source table and release, status, exact qualified observation and canonical refs, frozen chapter catalog and review link |

The selected visual direction is an editorial economic explainer: readable typography, sparing color, directly labeled zero-based bars and a visible source path. Alternatives deferred: an inventory dashboard (too many choices before the answer), and PDF-like chapters (poor progressive depth). Native controls, keyboard focus styling, responsive columns, accessible tables and print styling are the minimum; actual usability review is still required. No fabricated audience feedback, theme framework, deployment, backend or new research.

## Data boundary

The Python adapter verifies the integrated history hash, review row coverage/lineage/status and source rights, then filters individual values, comparisons, and claim prerequisites. It ships only eligible metric levels and comparisons and nulls without restricted refs; wholly excluded metrics contribute omission labels/reasons only. The UI reads this one bundle and formats values and chart coordinates; it never computes economics, personal budgets or new ratios. The chart scale is fixed across both anchors for this snapshot. If an intended story claim is withheld or a chart range no longer suits a future vintage, review/reselect the story rather than silently filling it in.

For this first prototype, a content review found that FHFA house-price growth outpaced private hourly nominal pay from the 2019 anchors, but was slightly lower from 2022. The publication claim wording is corrected in this PR, without edits to any accepted research observation, intermediate artifact or figure. Windows differ: September HPI versus November pay; no affordability ratio inferred.

## Review tasks (next checkpoint)

1. In the first view, explain nominal pay versus real pay, and whether the latest year differs from the longer comparison.
2. Switch the baseline to 2022; confirm all three charts have the new periods and the housing interpretation changes appropriately.
3. Choose median household income. Verify 2026 is unavailable, 2024–25 are allowed, and 2019/2022 comparisons are withheld (not zero).
4. Follow an indicator link to the evidence table, select a row and trace the original publisher, observation ID and release.
5. Download the CSV and JSON, ensuring only allowed numbers export. Check keyboard operation, legibility and no page overflow on actual mobile/desktop browsers. Then test with real readers.

The automated tests cover publication boundary and reproducibility; the author environment could not launch a Chromium binary or open the local HTML in its remote browser. Rendered desktop/mobile and interaction checks therefore remain pending (not passed). No deployment or Pages configuration is included. M1 acceptance requires maintainer review and a real reader trial; refine before expansion.
