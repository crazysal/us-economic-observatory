# CH-08 — Energy, grid, household utilities and physical resources

**v2026.12 · evidence cutoff December 26, 2026 Pacific · draft for maintainer review.** [Issue #11](https://github.com/crazysal/us-economic-observatory/issues/11).

The energy layer connects CH-07's investment and CH-06's prices to physical quantities. It measures what is sold, generated, installed, delivered and traded; it distinguishes these from modeled demand and proposed grid projects. The evidence does not establish which investment or policy caused each movement.

## 1. Rising electricity demand, uneven by customer class

The rolling trajectory starts with complete calendar years. Numbers below are TWh (1 TWh = one million MWh), as displayed in EIA's December 2026 vintage.

| Retail electricity sales | 2019 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Residential | 1,440 | 1,509 | 1,450 | 1,483 | 1,519 |
| Commercial | 1,361 | 1,391 | 1,408 | 1,451 | 1,503 |
| Industrial | 1,002 | 1,020 | 1,009 | 1,035 | 1,050 |
| All sectors | 3,811 | 3,927 | 3,874 | 3,975 | 4,080 |

| Matched Jan–Oct | 2024 | 2025 | 2026 preliminary | 2026 YoY |
|---|---:|---:|---:|---:|
| Residential | 1,258.6 | 1,287.1 | 1,315.8 | +2.23% |
| Commercial | 1,221.7 | 1,263.9 | 1,316.6 | +4.17% |
| Industrial | 865.3 | 880.2 | 883.0 | +0.32% |
| All sectors | 3,351.4 | 3,437.3 | 3,521.5 | +2.45% |

Source: [EIA Electric Power Monthly (EPM) table 5.1, December 22](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=table_5_01). Rolling 12 months through October 2026: **4,164.0 TWh** overall; commercial **1,556.0 TWh** surpassed residential **1,547.9 TWh** in that window. Commercial consumption covers a wide range of customers, including but not limited to data centers; industrial use is not a proxy for total industrial production. No full-year 2026 total is available at cutoff.

![Electricity demand](../../../figures/v2026.12/CH-08/01_electricity_demand.svg)

## 2. Electricity cost: price and quantity

Average retail rates, nominal cents/kWh:

| Full calendar year | 2019 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|
| Residential | 13.01 | 15.04 | 16.00 | 16.48 | 17.23 |
| Commercial | 10.68 | 12.41 | 12.59 | 12.75 | 13.37 |
| Industrial | 6.81 | 8.32 | 8.04 | 8.13 | 8.51 |
| All sectors | 10.54 | 12.36 | 12.68 | 12.94 | 13.56 |

| Matched Jan–Oct average | 2024 | 2025 | 2026 preliminary | 2026 YoY |
|---|---:|---:|---:|---:|
| Residential | 16.47 | 17.21 | 18.22 | +5.9% |
| Commercial | 12.80 | 13.37 | 14.07 | +5.2% |
| Industrial | 8.17 | 8.54 | 9.14 | +7.0% |
| All sectors | 12.98 | 13.57 | 14.39 | +6.0% |
| All-sector retail revenue, USD B | 435.137 | 466.489 | 506.688 | +8.6% |

Source: [EPM table 5.2 revenue](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_02), [table 5.3 retail prices](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_3).

Of the $40.199B increase in all-sector nominal retail revenue in matched Jan–Oct periods, the symmetric midpoint decomposition attributes about **$28.4B to realized effective price and $11.8B to volume**. Effective price is derived from the published revenue and volume (USD million, thousand MWh), P = 100R/Q in cents/kWh. The exact accounting identity is ΔR = ΔQ × mean(P)/100 + ΔP × mean(Q)/100. This is not a causal model: geography/customer mix can move the effective price, and neither price nor aggregate revenue represents the typical household's bill. Sector decompositions use their own effective prices and need not allocate the all-sector price/volume split identically. See [price_volume.csv](../../../data/processed/v2026.12/CH-08/price_volume.csv).

![Price and revenue](../../../figures/v2026.12/CH-08/02_electricity_price_revenue.svg)

### Geographic variation

October 2026 residential rates ranged widely in the selected state comparison: California 32.78, New York 28.59, Ohio 19.77, Virginia 17.89, Texas 16.17 and Washington 15.04 cents/kWh. October commercial electricity sales increased 15.3% in Arizona, 12.5% in Ohio, 9.9% in Virginia, 6.6% in California and 5.9% in Texas relative to October 2025. These are state-level, same-month observations, not a representative geographical ranking or a measurement of individual data centers. Weather, tariffs, market structure and customer/geographic mix can contribute; commercial class should not be identified with AI.

Sources: [EPM table 5.4A state volumes](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_04_a), [table 5.6A state retail prices](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_06_a). Frozen 15-state, 4-sector comparison.

![State retail electricity](../../../figures/v2026.12/CH-08/03_state_retail.svg)

## 3. Generation and installed capacity

| Net generation, TWh | 2019 full year | 2022 full year | 2025 full year | Jan–Oct 2025 | Jan–Oct 2026 | Matched YoY |
|---|---:|---:|---:|---:|---:|---:|
| Utility-scale total | 4,130.6 | 4,230.7 | 4,425.0 | 3,713.4 | 3,820.8 | +2.89% |
| Natural gas | 1,588.5 | 1,687.1 | 1,811.0 | 1,530.4 | 1,579.7 | +3.2% |
| Coal | 965.0 | 831.5 | 734.9 | 614.1 | 574.5 | −6.4% |
| Nuclear | 809.4 | 771.5 | 785.3 | 648.8 | 656.3 | +1.2% |
| Conventional hydro | 287.9 | 254.8 | 241.3 | 203.4 | 211.9 | +4.1% |
| Total solar incl. small-scale estimates | 106.9 | 205.1 | 393.3 | 348.0 | 408.2 | +17.3% |

Source: [EPM table 1.1](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_1_01). Generation includes energy not sold at retail; losses, transmission, own use, trade and scope differ. All-solar is an overlapping supplemental estimate, not additive to utility-scale total. The EPM detailed renewable generation table captured an inconsistent latest observation window; wind-only generation is not reconstructed from the aggregated other-renewables row. Wind capacity is measured separately.

![Generation mix](../../../figures/v2026.12/CH-08/04_generation_mix.svg)

Utility-scale net summer capacity rose from **1,099.1 GW at year-end 2019** to 1,161.4 GW at year-end 2022, 1,283.8 GW at year-end 2025 and 1,330.2 GW in October 2026. Reported net change Jan–Oct 2026: +46.4 GW, including utility solar +20.9, batteries +13.9, wind +8.3, gas +4.0 and coal −0.8 GW. Battery power capacity was 57.2 GW in October; its stored energy/duration is not captured. Installed MW are not produced MWh, reliably available peak MW or load; wind and solar capacity factors, storage duration and regional transmission matter.

Sources: [Electric Power Annual table 4.2A](https://www.eia.gov/electricity/annual/table.php?t=epa_04_02_a.html), [4.2B renewable capacity](https://www.eia.gov/electricity/annual/table.php?t=epa_04_02_b.html), [EPM table 6.1 actual net summer capacity](https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_6_01). Net change is as reported, including capacity adjustments, not simply counts of new units commissioned.

![Installed capacity](../../../figures/v2026.12/CH-08/05_capacity.svg)

## 4. Physical fuel flows and transport costs

| Matched January–September | Unit | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|
| Crude production | million bbl/day | 12.13 | 11.90 | 12.86 | 13.18 | 13.58 | 13.81 |
| Gross crude imports | million bbl/day | 6.97 | 6.32 | 6.49 | 6.62 | 6.21 | 6.32 |
| Gross crude exports | million bbl/day | 2.86 | 3.45 | 4.03 | 4.14 | 3.92 | 4.44 |
| Dry gas production | Tcf | 25.01 | 26.93 | 28.02 | 28.13 | 29.34 | 30.63 |
| LNG exports | Tcf | 1.23 | 2.91 | 3.15 | 3.20 | 3.91 | 4.73 |

Sources: EIA [crude production](https://www.eia.gov/dnav/peT/hist/LeafHandler.ashx?f=M&n=PET&s=MCRFPUS1), [gross crude imports](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=M&n=PET&s=MCRIMUS1), [gross crude exports](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=M&n=PET&s=MCREXUS1), [dry gas](https://www.eia.gov/dnav/ng/hist/n9070us2m.htm), [LNG export volumes](https://www.eia.gov/dnav/ng/hist/n9133us2m.htm), Nov 30, 2026; 2026 preliminary. Crude production is higher and gross exports larger than 2019; the US remains a net importer of **crude oil**, not necessarily of total petroleum. LNG exports are not all natural gas exports, and comparisons with dry production are scale context, not a reconciled natural gas balance. Monetary trade is owned by CH-09. Daily averages divide by actual days in the matched interval.

![Physical fuel supply](../../../figures/v2026.12/CH-08/06_fuel_supply.svg)

| Price, nominal | Matched month | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 | YoY |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| WTI, USD/bbl | Nov | 57.03 | 84.37 | 77.69 | 69.95 | 60.06 | 89.38 | +48.8% |
| Brent, USD/bbl | Nov | 63.21 | 91.42 | 82.94 | 74.35 | 63.80 | 95.66 | +49.9% |
| Regular gasoline, USD/gal | Nov | 2.598 | 3.685 | 3.318 | 3.053 | 3.050 | 3.820 | +25.2% |
| No. 2 diesel, USD/gal | Nov | 3.069 | 5.255 | 4.254 | 3.522 | 3.822 | 5.905 | +54.5% |
| Henry Hub, USD/MMBtu | Nov | 2.65 | 5.45 | 2.71 | 2.12 | 3.79 | 3.03 | −20.1% |
| Residential gas, USD/thousand ft³ | Sep | 17.61 | 24.52 | 22.05 | 22.46 | 24.41 | 26.05 | +6.7% |

Sources: EIA via FRED [WTI](https://fred.stlouisfed.org/data/MCOILWTICO.txt), [Brent](https://fred.stlouisfed.org/data/MCOILBRENTEU.txt); EIA [gasoline](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=M&n=PET&s=EMM_EPMR_PTE_NUS_DPG), [diesel](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?f=m&n=PET&s=emd_epd2d_pte_nus_dpg), [Henry Hub](https://www.eia.gov/dnav/ng/hist/rngwhhdM.htm), [residential gas](https://www.eia.gov/dnav/ng/hist/n3010us3m.htm). Price increases can coexist with more domestic physical production; domestic supply alone does not determine globally traded benchmark or local retail prices. Henry Hub spot gas and delivered household gas are different markets, units and latest months.

![Transport fuel prices](../../../figures/v2026.12/CH-08/07_fuel_prices.svg)

![Household utilities](../../../figures/v2026.12/CH-08/08_household_energy.svg)

## 5. Data centers, grid bottlenecks and water

Berkeley Lab's [June 2026 data-center energy report update](https://www.energy.gov/documents/united-states-data-center-energy-usage-report-2025-update) estimates 192 TWh in **2024** (4.7% of U.S. electricity). This is a modeled historical estimate, not a direct metered census. The original [December 2024 report](https://eta-publications.lbl.gov/sites/default/files/2024-12/lbnl-2024-united-states-data-center-energy-usage-report_1.pdf) estimated 76 TWh in 2018 and 176 TWh in 2023; those points are stored separately as an earlier modeling vintage, not joined to the revised series.

| Model case | Year | TWh/year | Share of projected US electricity |
|---|---:|---:|---:|
| Historical modeled estimate | 2024 | 192 | 4.7% (historical) |
| Reference scenario | 2028 | 464 | — |
| Reference scenario | 2030 | 649 | 11.8% |
| Compounded low scenario | 2030 | 521 | 9.5% |
| Compounded high scenario | 2030 | 843 | 15.3% |

The revised report treats 2025 onward as scenarios. No exact 2026 energy number is transcribed from a graph or treated as measured. The scenarios depend on hardware deployment, utilization, efficiency and forecast national load; the range is not a statistical confidence interval. The commercial electricity class is not a denominator or substitute for the modeled data-center series.

![Data center scenarios](../../../figures/v2026.12/CH-08/09_data_center_scenarios.svg)

Berkeley Lab's [July 1, 2026 Queued Up release](https://emp.lbl.gov/news/backlog-power-plants-seeking-transmission-grid-connection-eased-somewhat-2025-amidst) reports 2,061 GW of active proposed generation and storage at end-2025, including 773 GW solar, 749 storage, 253 gas and 220 wind. Active capacity is down 10% from end-2024, but of requests made in 2000–2020 only 13% of capacity had come online by end-2025 and 75% had withdrawn. Median time to commercial operation exceeded five years in the regions with available data. Not all projects proceed; storage power and generation capacity are not equivalent to round-the-clock supply. Do not interpret the queue as demand or predict completion rates from these cohort statistics. The separate [FERC infrastructure updates](https://www.ferc.gov/staff-reports-and-papers) and [NERC reliability assessments](https://www.nerc.com/our-work/assessments/long-term-reliability-assessments) are planning context, not counted as installed EIA stock; no proprietary planned-capacity table is redistributed.

![Grid queue](../../../figures/v2026.12/CH-08/10_interconnection.svg)

Water is site-specific. USGS estimates lower-48 withdrawals at **259.533 billion gallons/day in 2020** (all sectors, fresh/saline; livestock 2022 and aquaculture 2023 proxies). Thermoelectric plants withdrew 78.629 Bgal/day, of which 59.889 freshwater, and consumed 2.359 Bgal/day of freshwater (about 3.9% of freshwater withdrawals). Withdrawals may be returned; consumption removes water from local sources. Sources: [USGS total water use](https://www.usgs.gov/mission-areas/water-resources/science/total-water-use) and [thermoelectric use](https://www.usgs.gov/mission-areas/water-resources/science/thermoelectric-power-water-use), updated December 7 and September 2, 2026. 2020 modeled data cannot be treated as current 2026 conditions; 2015 method differs. A national data-center water meter series and current local water constraints are not established here.

![Water](../../../figures/v2026.12/CH-08/11_water.svg)

## 6. Cross-chapter interpretation

- CH-07 private electric-power construction ($149.4B SAAR, +16.1% YoY) and private data-center construction ($105.2B SAAR, +93.9%) are nominal October 2026 spending rates, not actual monthly construction outlays, energy consumed or installed capacity. The expansion of physical infrastructure is observable; converting dollars into deliverable electricity is a separate process.
- CH-06 November CPI electricity was +3.7% YoY, piped gas +3.5%, and all energy +14.1%; CPI indexes differ from EIA average retail revenue/volume and cannot be substituted for rates. October 2025 missing CPI electricity, piped gas and all energy stay unavailable in the inherited source, rather than being filled.
- CH-09 should own monetary energy/raw-materials trade and tariff exposures; CH-04 owns household expenses and balance sheets. Energy prices are one plausible transmission mechanism, not an attribution of observed household, payroll or headline inflation change to specific sources.

**Entering 2027:** nominal utility and transport costs rose while physical fuel supply, power generation and installed capacity grew. Commercial electricity demand grew much faster than industrial demand. The measured divergence, regional prices and interconnection timelines are meaningful constraints; the size and timing of the additional data-center load remain contingent, rather than an observed statistic.

## Reproducibility and limits

- [Frozen numeric points](points.csv), [source definitions](definitions.json), [series](series.csv), [sources](sources.csv), [localized preflight](preflight.json), [claims](claims.csv), [transforms](transforms.csv), [bundle manifest](bundle_manifest.json).
- [Rolling comparable trajectory](../../../data/processed/v2026.12/CH-08/rolling_trajectory.csv): annual, published windows and each monthly series' latest matched calendar month across the available years. [Fuel matched YTD](../../../data/processed/v2026.12/CH-08/fuel_ytd.csv), [retail price–volume](../../../data/processed/v2026.12/CH-08/price_volume.csv). Derived rows carry exact parent observation IDs.
- CH-06 and CH-07 exact atomic series reused from verified parent manifests, including original IDs and missingness. No prior frozen files modified.
- EPM annual history 2016–25; displayed monthly history 2024–Oct 2026; YTD 2024–26 and trailing 12 months ends October 2025/26. Capacity annual 2015–25 and Sep/Oct 2026 stocks. Fuel monthly 2019–latest Oct cutoff's released data (Sep physical, Nov benchmarks/retail). State subset explicitly selected; not a fifty-state ranking. No missing or future observations substituted. 2026 EIA observations treated conservatively as preliminary.
- Dated web-table capture, not a guarantee that a mutable source URL retains this vintage. Only selected numeric facts and references from LBNL; no third-party report or queue raw data distributed. Annual stock observations carry calendar-year intervals with end-period stock semantics. Scenario points distinct from historical series. Publication date known only by month for the LBNL reports uses conservative month-end upper bound.
- Run: `python research/v2026.12/CH-08/build.py --out build/ch08-review` (new directory). See [validation](validation.txt). Not an independent accuracy review or final publication clearance.
