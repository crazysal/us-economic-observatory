# CH-06 — Inflation, essential living costs and upstream prices

Run v2026.12 · cutoff December 26, 2026, Pacific · [issue #9](https://github.com/crazysal/us-economic-observatory/issues/9) · [ADM-01](https://github.com/crazysal/us-economic-observatory/pull/29). This chapter distinguishes changes in price levels, rates of inflation and actual household outlays, then connects them to wage purchasing power and the upstream cost environment. All observations are as available by the cutoff, not full-year 2026 actuals.

## Findings

**1. Inflation momentum cooled in November, not the cumulative price level.** The [BLS November CPI release](https://www.bls.gov/news.release/archives/cpi_12102026.htm) reported -0.1% month on month (SA), but +3.7% headline and +2.9% core year over year (NSA). The [BEA November PCE release](https://www.bea.gov/news/2026/personal-income-and-outlays-november-2026) reported +3.8% and +3.4% headline/core year over year. CPI-U SA was 30.8% above November 2019 and 12.9% above November 2022. Falling monthly inflation is not a return to previous prices. CPI and PCE differ in scope, weighting, and formula; do not treat one as a revision of the other.

**2. Cost pressure is uneven.** Shelter, food outside the home, utility prices and gasoline have risen by different amounts; medical prices rose less than headline CPI. These are category price indexes, not actual family bills. The November 2026 headline rate is partly an energy story: official gasoline inflation was 22.2% year over year, while electricity and piped gas were 3.7% and 3.5%. The monthly gasoline decline was compatible with a large annual gain.

| Monthly index or earnings measure | Nov 2019 to Nov 2026 | Nov 2022 to Nov 2026 | Nov 2025 to Nov 2026 |
|---|---:|---:|---:|
| CPI-U headline, SA | +30.8% | +12.9% | +3.7% |
| Core CPI-U, SA | +28.3% | +13.5% | +2.9% |
| PCE price index, SA | +27.7% | +12.4% | +3.8% |
| Food at home, SA | +33.7% | +8.4% | +3.1% |
| Food away from home, displayed FRED SA | +40.0% | +17.5% | +3.9% |
| Shelter, SA | +35.3% | +19.3% | +3.7% |
| Electricity, SA | +45.5% | +18.3% | +3.7% |
| Piped utility gas, SA | +55.3% | +3.1% | +3.5% |
| Gasoline, SA | +46.8% | +3.4% | +22.2% |
| Medical care, SA | +17.1% | +8.0% | +1.6% |
| Nominal private average hourly earnings, SA | +34.4% | +16.1% | +3.0% |
| CPI-adjusted hourly earnings proxy | +2.8% | +2.9% | -0.7% |
| Real DPI per capita, SAAR | +13.3% | +9.5% | +1.4% |

Rounded derived values from [matched November trajectory](../../../data/processed/v2026.12/CH-06/rolling_trajectory.csv), using the displayed December 2026 vintage. The official BLS CPI 12-month figures use NSA values and may differ from the SA calculation. The BLS Table A footnote marks food away from home as unadjusted in the published percentage table; the FRED historical series retains its displayed SA metadata. Figures use the corresponding table or series explicitly, not a splice.

**3. Real wage gains have been much smaller than nominal wage increases.** Private-sector average hourly earnings increased 34.4% relative to November 2019, but the same CH-03 CPI-adjusted measure increased only 2.8% and fell 0.7% over the latest year. The fixed-composition private-industry real ECI wage-cost proxy is only 0.2% above 2019 Q3 and -0.3% year over year in 2026 Q3. BEA real DPI per capita increased 13.3% since November 2019, a contrasting broader national income metric. These measures differ in exposure, workforce mixture, income sources, taxes, household composition and timing. None is median household prosperity.

**4. Budget exposure helps explain why aggregate inflation is not a personal spending benchmark.** The [2025 Consumer Expenditure Survey](https://www.bls.gov/news.release/archives/cesan_10292026.htm) was released October 29, 2026. Mean annual consumer-unit spending reached $81,905. Housing ($27,790), food ($10,633), transportation ($13,492), and healthcare ($6,470) totaled 71.3% of mean expenditures. Housing alone was 33.9%. Utilities, rents and health insurance are nested components; do not add them again. Spending growth reflects price, quantity, changes in mix and survey composition, rather than a pure price index. Ratios of means are not the mean of household-specific budget shares.

**5. The upstream picture is less benign than the November CPI monthly figure alone suggests.** [BLS PPI](https://www.bls.gov/news.release/archives/ppi_12152026.htm) final demand rose 5.7% year over year, while the [BLS import price release](https://www.bls.gov/news.release/archives/ximpim_12172026.htm) reported 9.7% for all imports, 46.9% fuel and 6.8% nonfuel. PPI measures producer receipts, not the CPI basket; import prices [exclude duties](https://www.bls.gov/mxp/questions-and-answers.htm). Do not attribute the difference to tariffs or predict exact CPI pass-through; exchange rates, margins, contracts, quantities, composition, inventory timing, domestic input costs and duties can all alter transmission. PCE goods and services inflation was relatively close in the latest year (+3.8% and +3.7% calculated), but since November 2019 services prices increased 31.4% versus 20.1% for goods.

## Figures

| Figure | Question |
|---|---|
| [01 — Inflation rates and levels](../../../figures/v2026.12/CH-06/01_inflation_rates_levels.svg) | How does lower inflation coexist with higher prices? |
| [02 — Essential costs](../../../figures/v2026.12/CH-06/02_essentials.svg) | Which household price indexes grew fastest? |
| [03 — Energy prices](../../../figures/v2026.12/CH-06/03_energy_prices.svg) | How do volatile fuel and utility prices differ? |
| [04 — Cumulative price levels](../../../figures/v2026.12/CH-06/04_price_level_comparison.svg) | How far from the 2019 and 2022 anchors? |
| [05 — Purchasing power](../../../figures/v2026.12/CH-06/05_wages_purchasing_power.svg) | Are nominal wages translating into real gains? |
| [06 — Upstream prices](../../../figures/v2026.12/CH-06/06_upstream_prices.svg) | Producer and trade price signals through time |
| [07 — Published latest rates](../../../figures/v2026.12/CH-06/07_latest_published_rates.svg) | Compare explicitly defined published November readings |
| [08 — PCE goods and services](../../../figures/v2026.12/CH-06/08_pce_goods_services.svg) | Where has consumer-price pressure accumulated? |
| [09 — Consumer expenditures](../../../figures/v2026.12/CH-06/09_consumer_expenditure.svg) | Actual survey mean dollars and expenditure shares |

## Input and provenance design

- 51 definitions; 5,210 observation/status rows; 10 claims; 9 figures. 16 new monthly FRED tables (BLS/BEA origin), 17 individually defined latest dated publisher rate points, 18 shared prior chapter definitions.
- [Panel](../../../data/processed/v2026.12/CH-06/panel.csv) holds selected factual monthly data, 2010-01 to 2026-11, with [metadata](fred_metadata.json) including exact table identifiers, units, adjustment, date range, FRED last-update and UTC retrieval. Each source row links the displayed table; dated releases supply independent latest-value checks. These are the displayed December vintage, not a reconstructed archive of every initial monthly release. No raw publisher files are claimed archived. BLS and BEA public-domain rules: [BLS](https://www.bls.gov/bls/linksite.htm), [BEA](https://www.bea.gov/help/faq/145).
- [Shared series mapping](shared_series.json): parent CH-03 wage, ECI and CPI; CH-04 PCE, real income and CE; CH-05 shelter/rent/utility price series. Build replays each accepted parent in a temporary directory, validates its manifest, then carries through the exact original definitions, observation IDs, source IDs, values, vintage, status and source rights. No second ingestion, no retroactive parent edits. The parent mapping is part of the chapter evidence; chapter-qualify all export keys and reconcile at INT-01.
- [Published latest points](release_points.csv) are individual publisher-listed 12-month rate observations. They are not a reconstructed level series. Separate identifiers prevent conflating an official NSA 12-month rate with the calculated SA rate.
- [Preflight](preflight.json) · [series](series.csv) · [sources](sources.csv) · [claims](claims.csv) · [transforms](transforms.csv) · [snapshot manifest](bundle_manifest.json) · [validation](validation.txt). Source availability and revision are source-specific; recent PPI/import/PCE points marked preliminary. CPI data gaps during October 2025 are explicitly blank; see [BLS missing-data FAQ](https://www.bls.gov/cpi/additional-resources/2025-federal-government-shutdown-impact-cpi-faq.htm). October 2026 YoY where the comparator is missing also remains blank. No 2026 annual expenditure survey yet.

## Reusable derived tables and definitions

| Artifact | Contract / lineage |
|---|---|
| Monthly metrics (generated only: derived_monthly.csv) | series_id + period_start joins to the chapter observation. Month-on-month and three-month annualized change only when SA/SAAR and required values are present; YoY uses exact same month. Three-month annualized change = 100*((level/level three months earlier)^4-1), never a forecast. Rebase independently to Nov 2019 and Nov 2022. Latest level status retained; transformation statuses are not new publisher observations. |
| [Rolling trajectory](../../../data/processed/v2026.12/CH-06/rolling_trajectory.csv) | November 2019 through 2026 same-month levels; 2010–19 November CAGR for long context, latest YoY, cumulative 2019/22 changes; no partial-year annualization. |
| [Real hourly wage](../../../data/processed/v2026.12/CH-06/wages.csv) | 100*(CES0500000003/CPIAUCSL)/(November 2019 same ratio). All monthly values agree with the accepted CH-03 table to its published precision. |
| [Real wage-cost benchmark](../../../data/processed/v2026.12/CH-06/wage_quarterly.csv) | ECIWAG divided by complete quarter-average CPIAUCSL, rebased 2019 Q3=100. 2025 Q4 blank because October CPI unavailable. No mixing quarter-end and quarter mean. |
| [CE outlays](../../../data/processed/v2026.12/CH-06/annual_ce.csv) | Calendar-year mean expenditure levels and ratios to ce_spending; nested flag identifies nonadditive subcategories. |

The full monthly metrics table is generated on replay rather than committing another 428 KB convenience table. Derived tables use chapter-qualified source definitions, not global keys. Formula inputs are visible in the tables and builder; claim transforms link exact parent observation IDs. A later canonical indicator catalog should promote selected metrics and computation/lineage as needed, not independently recalculate the dashboard.

## Coverage limits and next interfaces

- Direct long-run fuel/nonfuel import subindexes and detailed tariff-inclusive landed prices were not established in this chapter; the latest published split and full aggregate import/export series are included. CH-09 owns trade product/value/quantity composition and realized duties.
- Motor vehicle insurance lacks a reliable historical November comparison from the recovered tables; no invented series or annual rate. CE transportation and health-insurance outlays are not the motor-insurance CPI index.
- CE averages have sampling and coverage limitations; 2025 collection disruption affects estimation. No individualized cost-of-living basket, state/metro inflation extrapolation, or causal pass-through estimate.
- CH-07 investment and industrial producer data; CH-08 physical fuel/electricity demand, supply and bills; CH-09 tariff and trade exposure; CH-10 monetary transmission. Do not repeat the historical CPI or wage panels. INT-01 should reconcile equal series IDs with their retained parent evidence and distinguish official rate points from index-derived rates.

## Build and review

From repository root, Python 3.12.16, standard library only:
```sh
python research/v2026.12/CH-06/build.py --out build/ch06
python tools/vintage.py verify build/ch06/snapshots/staged/v2026.12/CH-06
```
Choose a fresh output directory. The builder is offline, verifies accepted upstream manifests, uses the shared chart primitives, validates the bundle, and stages a checksummed snapshot. Validation does not independently certify economics or source truth. The claims remain pending independent review.
