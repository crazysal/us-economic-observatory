# CH-01 — Output, income and productivity

**Cutoff:** December 26, 2026, Pacific time. Latest common quarter: 2026Q3. Review draft; no final report or forecast.

The question is whether strong aggregate output is translating into household-relevant output and labor compensation, and how much of the latest expansion is broad-based rather than investment-led.

## Evidence

| Measure (Q3 vs Q3) | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 | 2026 YoY |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nominal GDP, $T SAAR | 21.72 | 26.34 | 28.06 | 29.57 | 31.18 | 33.07 | 6.1% |
| Real GDP, chained 2017 $T SAAR | 20.84 | 22.12 | 22.83 | 23.50 | 24.11 | 24.66 | 2.3% |
| Real GDI, chained 2017 $T SAAR | 20.69 | 22.20 | 22.68 | 23.37 | 24.10 | 24.80 | 2.9% |
| Real GDP/person, chained 2017 $k SAAR | 63.02 | 66.12 | 67.65 | 69.02 | 70.47 | 71.90 | 2.0% |
| Nonfarm business output/hour, 2017=100 | 104.13 | 109.59 | 112.86 | 116.37 | 119.46 | 122.32 | 2.4% |
| Nonfarm business hours, 2017=100 | 103.17 | 104.73 | 105.25 | 105.31 | 105.68 | 105.90 | 0.2% |
| Nonfarm business real compensation/hour, 2017=100 | 102.30 | 105.31 | 106.14 | 108.41 | 109.72 | 110.52 | 0.7% |
| Nonfarm business labor share, 2017=100 | 98.95 | 98.15 | 96.57 | 96.42 | 95.25 | 93.28 | -2.1% |
| Adjusted corporate profits, nominal $T SAAR | 2.50 | 3.49 | 3.62 | 3.69 | 4.05 | 4.91 | 21.2% |

Source: [BEA December 23 release](https://bea.gov/news/2026/gdp-third-estimate-industries-corporate-profits-state-gdp-and-state-personal-income-3rd), [BLS December 8 release](https://www.bls.gov/news.release/archives/prod2_12082026.htm); exact FRED series, units, vintages and URLs in [series.csv](series.csv) and [sources.csv](sources.csv). Values rounded for display from [rolling_q3.csv](../../../data/processed/v2026.12/CH-01/rolling_q3.csv). All earlier quarters use the December 2026 revised history, not their original release estimates.

### 1. Output is expanding, but pace and denominator matter

The third estimate of Q3 reported **4.3% annualized real GDP growth** (about 1.0% in the quarter itself), versus **2.3% year-over-year**. GDI increased at 4.6% annualized and 2.9% YoY. The independent income-side measure is consistent with expansion, not a GDP-only signal. The first three quarters of 2026 average 2.4% above the same 2025 window; this is not a full-year 2026 estimate.

Since Q3 2019, real GDP grew 18.3%, while real GDP per capita grew 14.1%. Real GDP's annualized trend (2.43% since 2019Q3 vs 2.38% in 2010Q3–2019Q3; 2.06% in 2000Q3–2019Q3) does not establish a historic aggregate-output boom. The latest quarter was stronger than that trend. Per-capita output does not describe median household income or purchasing power.

### 2. Investment and consumption drove the quarter, with a substantial trade offset

BEA's published Q3 contribution measures are in percentage points of annualized real GDP growth.

| Component | Contribution (pp) |
|---|---:|
| Consumption | +2.64 |
| Gross private domestic investment | +3.80 |
| — fixed investment (within investment) | +1.98 |
| — change in inventories (within investment) | +1.82 |
| Government spending and investment | +0.95 |
| Net exports | -3.14 |
| — exports (within net exports) | -0.60 |
| — imports (within net exports) | -2.54 |
| Total (four top-level components) | +4.25 |

Inventory accumulation accounts for a material part of investment's contribution, so do not equate total investment growth with productive capacity or technology CapEx. At the same time, real final sales to private domestic purchasers rose 5.5% annualized and 3.4% YoY: underlying private demand was not solely an inventory effect. BEA identifies information and durable goods manufacturing as leading industry contributors; wholesale trade was a drag. We have not quantified historical industry contributions here.

### 3. Strong productivity is not equivalent to widespread labor gains

Between Q3 2019 and Q3 2026, nonfarm business real output rose 20.6%, output per hour 17.5%, hours worked 2.6%, and real hourly compensation 8.0%. Labor share's *index* fell 5.7% (relative change, not percentage points). BLS reports actual labor share at 52.7% in Q3 2026, its lowest reported level in the series beginning in 1947. Manufacturing productivity, meanwhile, rose only 2.0% over the matched 2019–26 interval. The series use different output definitions, so do not treat manufacturing output as the same measure as nonfarm business output.

![Output, work and compensation](../../../figures/v2026.12/CH-01/output_work.svg)

This is evidence of a descriptive output/compensation divergence. It is not evidence that AI, specific tariff changes or immigration policy caused it. Total hours do not distinguish employment counts, occupation mix or the distribution of compensation. CH-03 should test those mechanisms with payrolls, hours, vacancies, layoffs and wages; CH-04 must test household income and wealth; CH-07 must distinguish fixed investment from inventories and identify actual AI infrastructure expenditure.

### 4. Profits and regional output reinforce why aggregate GDP is incomplete

National-income corporate profits with inventory valuation and capital consumption adjustments reached $4.91T at an annual rate, up 21.2% YoY; adjusted after-tax profits rose 18.2%. These are current-dollar estimates, not inflation-adjusted profits or listed-company earnings. The BEA release reports a $200.9B rise at an annual rate over the previous quarter. These are not cash flow or net income for the typical firm.

All 50 states and DC posted positive Q3 annualized real GDP growth in the BEA release. Selected-state trajectories vary substantially: real output rose 32.3% in TX, 30.8% in FL, 27.4% in AZ, 24.0% in WA, 21.5% in NV, 18.7% in CA and 16.0% in NY from Q3 2019. These are aggregate state levels, not per-capita or cost-adjusted living standards. The state panel is purposefully limited to the seven states in PLAN.md, not a national state ranking.

## Data and reproducibility

- [quarterly_panel.csv](../../../data/processed/v2026.12/CH-01/quarterly_panel.csv): 43 defined series, 4,215 numeric observations. National level and contribution series cover 2000Q1–2026Q3; 14 real/nominal selected-state series start 2005Q1; the actual BLS labor-share percentage has only Q3 2026. Empty cells outside this coverage mean not collected, never zero.
- [rolling_q3.csv](../../../data/processed/v2026.12/CH-01/rolling_q3.csv): matched Q3 anchors, QoQ annualized and YoY growth, since-2019 and since-2022 changes, comparable historical CAGRs.
- [annual_windows.csv](../../../data/processed/v2026.12/CH-01/annual_windows.csv): annual averages of complete quarters (SAAR levels or quarterly index averages), matched January–September averages, trailing-four-quarter averages and matched growth. The per-capita averages are calculated from quarterly per-capita figures; they are not a replacement for an official annual population-denominator estimate. No annual aggregation of signed quarterly growth contributions or percentage-level labor share.
- Each column joins to one strict definition and dated source register row. FRED public table pages supplied all historical series; titles, exact IDs, units, update timestamps, and rights are recorded. Values transcribed from table output are frozen in the committed panel. Original web response bytes were not downloadable through the current retrieval route; no claim of raw publisher-file hashes or successful ALFRED retrieval. The dated BEA/BLS releases are the point-in-time release checks; FRED table links are mutable. Retrospective comparisons use this frozen panel, not a later download. Future acquisition can use BEA archived datasets, BLS archives and ALFRED with exact vintage selectors.
- Methods: QoQ annualized = 100 × ((level / previous quarter)^4 − 1); YoY uses Q minus four quarters; CAGR uses matched-quarter endpoints and elapsed years; indexes rebased to an observed baseline. Annualized levels are averaged, not summed; chained-dollar component levels are never added. Growth from signed contributions or zero denominators is not computed. Claim and transform rows use stable observation IDs and source IDs.

Run from repository root with Python 3.12.16 (standard library only):

```sh
python research/v2026.12/CH-01/build.py --out build/ch01-replay
python tools/vintage.py verify build/ch01-replay/snapshots/staged/v2026.12/CH-01
```

This reconstructs the seven-file chapter bundle, comprehensive quarterly metrics (including rolling four-quarter means), the review tables, the chart and a verified staged manifest. The frozen compact panel is the sole numerical input. See [validation.txt](validation.txt) for checks, [claims.csv](claims.csv) for claims pending review, and [transforms.csv](transforms.csv) for lineage.

## Limits and next cross-checks

- Q4/full-year 2026 unavailable at cutoff. December source revisions will not be silently replaced. No historical as-originally-published estimates are acquired in this first release; only the December-restated series and Q3 release evidence are frozen.
- No complete 50-state/metro panel, state GDP per capita or historical industry series. Seven state totals cover the planned geographic cross-section; industry details, all-state breadth, and metro output are known follow-on dimensions. Residential/nonresidential and equipment/structures/IP levels are deferred to the investment/real-estate chapters. No spurious regional chain-dollar aggregation.
- GDP/GDI are aggregate flows; output per person, real pay, labor share, and corporate profits have different measurement universes. The data support a divergence hypothesis, not a causal attribution. Integration must also consider real household disposable income, labor-force composition, inflation, interest costs and the composition of investment.
