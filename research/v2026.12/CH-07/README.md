# CH-07 — Investment, technology CapEx and production

**v2026.12 · evidence cutoff December 26, 2026 Pacific · draft for maintainer review.**
[Issue #12](https://github.com/crazysal/us-economic-observatory/issues/12). This chapter separates the domestic investment and physical-capacity cycle from global consolidated corporate spending, financing and employment. No inference of AI causation from the aggregate series.

## 1. Investment is expanding unevenly

Quarterly BEA real private fixed investment, chained 2017 USD billions at seasonally adjusted annual rates (SAAR). Matched Q3 periods:

| Component | 2019 | 2022 | 2025 | 2026 | 2026 YoY |
|---|---:|---:|---:|---:|---:|
| Nonresidential | 2,983 | 3,211 | 3,790 | 4,131 | +9.0% |
| Residential | 770 | 809 | 759 | 738 | −2.8% |
| Structures | 664 | 594 | 688 | 670 | −2.6% |
| Equipment | 1,242 | 1,236 | 1,469 | 1,680 | +14.3% |
| Intellectual property products | 1,076 | 1,388 | 1,643 | 1,809 | +10.1% |
| Information processing equipment and software | 899 | 1,202 | 1,536 | 1,883 | +22.6% |
| Software | 470 | 682 | 873 | 1,011 | +15.8% |

Source: [BEA December 23 third estimate](https://www.bea.gov/index.php/news/2026/gdp-third-estimate-industries-corporate-profits-state-gdp-and-state-personal-income-3rd), atomic series in [sources.csv](sources.csv); same December vintage via FRED. Chained-dollar components are not additive; equipment/software spans two categories; software is part of IP products. Nominal nonresidential investment was $4.96T SAAR, a different price basis. Growth is not identical to GDP growth. Reused CH-01 real GDP was +2.3% YoY in Q3, with fixed investment contributing +1.98 percentage points to annualized quarter-on-quarter growth and inventories +1.82 points; not equivalent to the YoY rates.

![Real investment](../../../figures/v2026.12/CH-07/01_real_investment.svg)

## 2. Physical output, installed capacity and construction

| Indicator | Match | 2019 | 2022 | 2025 | 2026 | 2026 YoY |
|---|---|---:|---:|---:|---:|---:|
| Industrial production, index | Nov | 100.8 | 100.0 | 100.4 | 102.3 | +1.8% |
| Manufacturing production, index | Nov | 100.7 | 99.4 | 99.6 | 101.9 | +2.4% |
| Manufacturing capacity, output-index units | Nov | 131.3 | 129.4 | 130.6 | 132.1 | +1.2% |
| Total capacity utilization | Nov | 77.0% | 78.0% | 76.4% | 76.7% | +0.3 pp |
| Manufacturing utilization | Nov | 76.7% | 76.8% | 76.3% | 77.2% | +0.9 pp |
| Computer/electronic product output | Nov | 91.0 | 102.5 | 114.3 | 120.1 | +5.0% |
| Semiconductor/electronic components output | Nov | 83.9 | 102.0 | 120.7 | 137.2 | +13.7% |
| Computer/peripheral equipment output | Nov | 100.2 | 99.8 | 186.6 | 223.0 | +19.5% |
| All construction, nominal $B SAAR | Oct | 1,445.1 | 1,914.4 | 2,241.1 | 2,215.7 | −1.1% |
| Private nonresidential construction, $B SAAR | Oct | 525.0 | 633.6 | 776.8 | 800.5 | +3.1% |
| Private manufacturing construction, $B SAAR | Oct | 78.9 | 140.7 | 201.6 | 166.3 | −17.5% |
| Private data-center construction, $B SAAR | Oct | — | — | 54.3 | 105.2 | +93.9% |
| Private general office construction, $B SAAR | Oct | — | — | 51.1 | 45.9 | −10.1% |
| Private computer/electronic/electrical manufacturing construction, $B SAAR | Oct | — | — | 84.4 | 51.9 | −38.5% |
| Private electric-power construction, $B SAAR | Oct | — | — | 128.6 | 149.4 | +16.1% |

Sources: [Fed G.17 December 16, 2026](https://www.federalreserve.gov/releases/G17/20261216/g17.pdf), [Census December 1 construction release](https://www.census.gov/construction/c30/current/), [private detailed SA table](https://www.census.gov/construction/c30/pdf/privsa.pdf), [Census construction definitions](https://www.census.gov/construction/c30/definitions.html). G.17 production uses 2022 output=100; capacity is in the same output-index scale, not its own 2022 level=100. Capacity utilization is output divided by capacity, not a measure of shortages or profitability.

Broad industrial production and construction are much less buoyant than the selected technology subindustries. Manufacturing construction is down from last year's elevated base, but still above 2019 in nominal dollars. The data-center rate nearly doubled; this is construction put in place, neither data-center servers/chips nor annual actual outlays. Data centers are a subcategory **inside private office**, not an addition to CH-05 total office construction. The detailed table only captures October 2025 and June–October 2026; no undocumented historical values or interpolated months. Private electric-power construction is not electricity generation/demand; CH-08 will own the resource quantities.

![Industrial capacity](../../../figures/v2026.12/CH-07/02_industrial_capacity.svg)
![Technology production](../../../figures/v2026.12/CH-07/03_technology_production.svg)
![Construction divergence](../../../figures/v2026.12/CH-07/04_construction_divergence.svg)

## 3. Business formation and orders

November nominal new durable-goods orders were $340.6B (+5.0% YoY), and core capital-goods orders (nondefense excluding aircraft) were $88.0B (+11.9% YoY). These are monthly flows, not SAAR or delivered goods.

| Indicator, SA | Nov 2019 | Nov 2022 | Nov 2025 | Nov 2026 |
|---|---:|---:|---:|---:|
| EIN applications | 293,995 | 416,955 | 547,644 | 513,508 |
| High-propensity applications | 110,936 | 142,687 | 144,200 | 143,993 |
| Information high-propensity applications | 1,624 | 1,695 | 1,682 | 1,701 |

Applications are −6.2% YoY while the high-propensity subset is −0.1%; these measure intent, not employer starts. [BLS BED table 8](https://www.bls.gov/news.release/archives/cewbd_10282026.htm) counted 323,000 private establishment births in Q1 2026 (260,000 in Q1 2019, 350,000 in Q1 2022). Deaths are intentionally absent for the most recent three quarters; latest aligned quarter Q2 2025 had 309,000 births and 310,000 deaths. BED establishments differ from Census firms. Census BDS is lagged; BED supplies actual payroll-based quarterly evidence rather than treating projected formations as actual.

Sources: [Census M3 December 23 advance release](https://www.census.gov/manufacturing/m3/adv/current/index.html), [Census BFS November 2026 release](https://www.census.gov/newsroom/press-releases/2026/business-formation-statistics-dec11.html), and the dated BED release.

![Business formation](../../../figures/v2026.12/CH-07/05_business_dynamics.svg)
![Capital goods orders](../../../figures/v2026.12/CH-07/06_capital_goods_orders.svg)

## 4. Four-company CapEx: independent verification and cash coverage

All figures below are nominal **global consolidated** USD billions, matched January–September. Cash purchases/additions of PP&E are positive outflow magnitudes, before disposals/incentives, excluding financing lease principal and noncash asset additions. Historical Meta 2019–20 labels the cash line *net*; those two total comparisons are approximate on the newer gross definition.

| Jan–Sep | Amazon | Alphabet | Meta | Microsoft | Total |
|---|---:|---:|---:|---:|---:|
| 2019 | 11.549 | 17.496 | 11.002* | 10.001 | 50.048* |
| 2020 | 25.317 | 16.802 | 10.502* | 13.418 | 66.039* |
| 2021 | 42.118 | 18.257 | 13.290 | 17.351 | 91.016 |
| 2022 | 47.053 | 23.890 | 22.388 | 18.494 | 111.825 |
| 2023 | 38.141 | 21.232 | 19.601 | 25.467 | 104.441 |
| 2024 | 55.165 | 38.259 | 22.831 | 39.748 | 156.003 |
| 2025 | 92.297 | 63.596 | 48.308 | 53.218 | 257.419 |
| 2026 | 175.670 | 131.953 | 83.055 | 106.045 | **496.723** |

*Meta reported net purchases in the 2020 filing. The 2026 total independently corroborates the FND-01 $496.723B lead; +93.0% versus 2025, 4.44× 2022. It is not GDP investment, US-only spending, a measure of AI-only spend, company guidance, or an annual forecast.*

Microsoft January–September 2026 = FY ending June 2026 cash additions $115.948B − six months ending December 2025 $49.270B + three months ending September 2026 $39.367B = $106.045B. Same exact formula for each comparable flow and year. All raw statement periods remain preserved, and calendarized rows contain their observation IDs. The cohort sum is not a measure of national output (including possible transactions between firms).

| Jan–Sep 2026, global $B | Revenue | Operating income | Net income | Operating cash flow | Cash PP&E | FCF proxy | Disclosed depreciation-related line¹ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Amazon | 584.1 | 79.4 | 113.6 | 113.8 | 175.7 | −61.8 | 59.9 |
| Alphabet | 357.3 | 121.0 | 201.2 | 127.1 | 132.0 | −4.8 | 22.0 |
| Meta | 181.7 | 54.6 | 52.5 | 96.9 | 83.1 | 13.8 | 19.5 |
| Microsoft | 265.2 | 124.9 | 104.2 | 160.1 | 106.0 | 54.1 | 32.9 |
| Four total | 1,388.2 | 380.0 | 471.5 | 498.0 | 496.7 | **1.3** | Not summed |

FCF proxy = operating cash flow − cash PP&E; it is not the different FCF definitions reported by companies. In Jan–Sep 2025 the combined proxy was $144.3B, with CapEx consuming 64.1% of operating cash flow, versus 99.7% in 2026. Combined revenue +19.9% and operating income +22.2% demonstrate that cash pressure coexists with rising sales and operating profits. Meta operating income −6.7% is a contrary example. Net income includes large nonoperating items and is not a pure operations benchmark.

¹ Depreciation disclosure scopes differ: Amazon's includes PP&E, capitalized content, operating lease assets and other; Alphabet includes impairment through 2023 and PP&E depreciation thereafter; Meta D&A; Microsoft depreciation, amortization and other, affected by filing comparative reclassifications (e.g., the Sep 2025 comparative in the Sep 2026 filing differs from Sep 2025 as originally published). No aggregate depreciation series or mechanically comparable across-firm depreciation ratio is asserted.

**Leases are economically material and not cash PP&E.** Jan–Sep 2026 finance-lease financing payments: Amazon $1.296B, Alphabet $1.950B, Meta $2.769B, Microsoft $2.761B (calendarized), totaling $8.776B. Noncash finance-lease additions reported by Amazon ($3.600B, net of remeasurements/modifications), Alphabet ($2.987B), Microsoft ($14.323B calendarized); comparable Meta flow not captured, so no four-company noncash lease-adjusted total. Meta did disclose $11.704B gross finance-lease ROU assets and ~$355.73B of future uncommenced operating/finance lease obligations at September 30; neither is a spending flow. See stock observations for finance-lease liabilities. Financing principal pays existing obligations; finance-lease asset additions and operating leases are separate. Do not add liability or future commitments to CapEx.

Primary filings: [Amazon Q3 2026](https://www.sec.gov/Archives/edgar/data/1018724/000101872426000040/amzn-20260930.htm), [Alphabet Q3 2026](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm), [Meta Q3 2026](https://www.sec.gov/Archives/edgar/data/1326801/000162828026066773/meta-20260930.htm), [Microsoft FY26](https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/msft-20260630.htm), [Microsoft H1 FY26](https://www.sec.gov/Archives/edgar/data/789019/000119312526027207/msft-20251231.htm), [Microsoft Q1 FY27](https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/msft-20260930.htm). All historical filing URLs and acceptance times in [issuer_filings.json](issuer_filings.json). Selected numerical facts only; no company documents redistributed.

![Hyperscaler cash CapEx](../../../figures/v2026.12/CH-07/07_hyperscaler_cash_capex.svg)
![Profit and cash coverage](../../../figures/v2026.12/CH-07/08_profit_and_cash_coverage.svg)

## 5. Capital and labor: descriptive divergence, not causal identification

| Company, worldwide people | 2019 | 2022 | 2025 | 2026 | YoY |
|---|---:|---:|---:|---:|---:|
| Amazon | 750,000 | 1,544,000 | 1,578,000 | 1,638,000 | +3.8% |
| Alphabet | 114,096 | 186,779 | 190,167 | 204,757 | +7.7% |
| Meta | 43,030 | 87,314 | 78,450 | 66,775 | −14.9% |
| Microsoft | 144,000 | 221,000 | 228,000 | 223,000 | −2.2% |

Amazon, Alphabet and Meta as of September 30; Microsoft approximate full-time people as of June 30. Amazon includes full-time and part-time employees, excludes contractors and temporary personnel. Global employment changes are not net US tech payroll changes; Microsoft separately disclosed US full-time employment 125,000 → 121,000 in June 2025–2026. Sources: issuer filings above plus [Amazon quarterly supplemental results](https://ir.aboutamazon.com/news-release/news-release-details/2026/Amazon-com-Announces-Third-Quarter-Results/), with exact annual citations for all 2019–2026 points in the source ledger.

US CES payroll jobs (same accepted CH-03 evidence, November 2026): Information 2.739M (−3.8% YoY), computer systems design 2.351M (−1.3%), manufacturing 12.697M (+0.8%), construction 8.372M (+1.1%), total nonfarm 159.209M (+0.5%). Information is not all white-collar technology jobs. Computer systems design is in professional/business services, not Information; the two series are not the whole technology labor market. Amazon's workforce includes logistics and retail. At the cutoff, the evidence supports a **shift in capital intensity** and uneven labor outcomes, not the claim that all tech employment is shrinking or that a specific dollar of AI spending caused a specific layoff. Test productivity, labor mix, demand, acquisitions, trade, financing and immigration lags in integration; do not attribute them here.

![Capital and labor context](../../../figures/v2026.12/CH-07/09_capital_labor_context.svg)

## 6. Reuse, reproducibility and localized coverage decisions

- **Frozen inputs:** [panel.csv](../../../data/processed/v2026.12/CH-07/panel.csv) (24 federal series 2010–latest), [fred_metadata.json](fred_metadata.json), [detail_construction.csv](detail_construction.csv) (selected exact Census table entries), [bed_table8.csv](bed_table8.csv) (2016–2026 Q1, preserved missing deaths), [issuer_periods.csv](issuer_periods.csv), [issuer_points.csv](issuer_points.csv), [issuer_filings.json](issuer_filings.json). Current pages with rolling URLs are tied to the recorded December publication/display stamp; short detailed Census history remains a gap until a documented vintage-compatible historical source is acquired.
- **Reuse, not replication:** 15 accepted series from CH-01/03/05, via [shared_series.json](shared_series.json). Rebuild and compare their manifests before copying the exact observation and source IDs. No new discovery IDs for the same accepted GDP, payroll or construction measures.
- **Reusable tables:** [rolling_trajectory.csv](../../../data/processed/v2026.12/CH-07/rolling_trajectory.csv) (matched latest seasonal period for 2019–2026; rate changes in pp, missing cells blank); [issuer_calendar_ytd.csv](../../../data/processed/v2026.12/CH-07/issuer_calendar_ytd.csv) (long calendarized metrics, exact input IDs/formulas); [issuer_headcount.csv](../../../data/processed/v2026.12/CH-07/issuer_headcount.csv) (dated stocks, source observation IDs). Underlying normalized ledgers use irregular issuer period boundaries, so FY flows and calendar year comparisons cannot be mistakenly joined solely by year. No source-raw issuer files are committed; numeric facts and links only. Federal data citation rights in preflight; issuer filings reference-only.
- **Review artifacts:** [series](series.csv), [sources](sources.csv), [preflight](preflight.json), [claims](claims.csv), [transforms](transforms.csv), [manifest](bundle_manifest.json), [validation](validation.txt). Wording is provisional pending maintainer source/semantic review. The proof is the source, not successful arithmetic alone.

```sh
python research/v2026.12/CH-07/build.py --out build/ch07-replay
python -m tools.replay_release v2026.12 --out build/replay-v2026.12-ch07 --export
```

No forecasts, no inferred AI-only spending, no new national reconciliation of company cash flows. No integrated release or PDF publication yet. Keep source vintages immutable. Later runs refresh atomic sources and compare as-published and restated trajectories separately.
