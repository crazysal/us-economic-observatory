# CH-11 — Federal fiscal standing and external spending

**v2026.12 · cutoff December 26, 2026 Pacific · draft for maintainer review.** [Issue #13](https://github.com/crazysal/us-economic-observatory/issues/13).

Nominal economic output and federal receipts have expanded since 2019, but debt and debt service have grown faster. The important distinction is between the continuing primary deficit and the interest cost of accumulated debt. Foreign assistance is materially smaller than either, and state/local finances have their own accounting and transfer dependencies. None of these figures alone establishes insolvency or forecasts a fiscal crisis.

## 1. Federal fiscal trajectory

Federal fiscal years run October 1–September 30. Nominal USD trillions except ratios. Treasury [Monthly Treasury Statement (MTS)](https://fiscaldata.treasury.gov/datasets/monthly-treasury-statement/summary-of-receipts-and-outlays-of-the-u-s-government) Table 9, original September reports; FY2023 is the prior-year column of the [September 2024 report](https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_202409.pdf). Ratios use the exact accepted CH-01 nominal GDP SAAR quarterly series averaged over the four matching fiscal quarters. This combines a fixed current GDP vintage with separately dated historical budget prints; it is not an as-of-each-year GDP reconstruction.

| Federal fiscal year | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Receipts ($T) | 3.462 | 3.420 | 4.046 | 4.896 | 4.439 | 4.919 | 5.235 | 5.403 |
| Net outlays ($T) | 4.447 | 6.552 | 6.818 | 6.272 | 6.135 | 6.752 | 7.010 | 7.396 |
| Deficit ($T) | 0.984 | 3.132 | 2.772 | 1.375 | 1.695 | 1.833 | 1.775 | 1.992 |
| Primary deficit ($T) | 0.609 | 2.787 | 2.420 | 0.900 | 1.036 | 0.951 | 0.805 | 0.941 |
| Net interest ($T) | 0.376 | 0.345 | 0.352 | 0.475 | 0.659 | 0.882 | 0.970 | 1.052 |
| Nominal GDP ($T) | 21.286 | 21.337 | 23.062 | 25.572 | 27.403 | 29.015 | 30.478 | 32.250 |
| Deficit/GDP (%) | 4.62 | 14.68 | 12.02 | 5.38 | 6.19 | 6.32 | 5.83 | 6.18 |
| Net interest/receipts (%) | 10.85 | 10.08 | 8.71 | 9.70 | 14.85 | 17.92 | 18.54 | 19.46 |

The FY2026 deficit is above FY2025, but far below the pandemic-year share of output. The budget's structural exposure is visible even after the pandemic adjustment: FY2026 contains a primary deficit of about $941B and net interest of $1.052T. Both matter. Net interest alone is nearly one-fifth of receipts, up from about one-tenth in 2019; it is not principal repayment.

The [September 2026 print](https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_202609.pdf) reports $5.403327T receipts and $7.395800T outlays. The [November 2026 print, Table 1](https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_202611.pdf) revises these to $5.403328T and $7.391654T, a $1.988326T deficit (roughly $4.1B less). The revised aggregate is frozen separately, not silently substituted under original function components. The [CBO fiscal-year review, Nov 9](https://www.cbo.gov/publication/61986) provides an independent scale check and comparison with the earlier baseline.

![Federal fiscal trajectory](../../../figures/v2026.12/CH-11/01_federal_budget.svg)

### Revenue and outlay composition

Selected functions and receipt categories, USD billions (same original-print convention).

| Indicator | FY2019 | FY2022 | FY2023 | FY2024 | FY2025 | FY2026 |
|---|---:|---:|---:|---:|---:|---:|
| Individual income taxes | 1,718 | 2,632 | 2,176 | 2,426 | 2,656 | 2,846 |
| Corporation income taxes | 230 | 425 | 420 | 530 | 452 | 381 |
| Employment/general retirement receipts | 1,197 | 1,411 | 1,558 | 1,653 | 1,686 | 1,754 |
| Net customs duties | 71 | 100 | 80 | 77 | 195 | 173 |
| Social Security | 1,044 | 1,219 | 1,354 | 1,461 | 1,581 | 1,667 |
| Medicare | 651 | 755 | 848 | 874 | 997 | 1,073 |
| Health (separate function) | 585 | 914 | 889 | 912 | 979 | 1,026 |
| National defense | 688 | 767 | 821 | 874 | 917 | 965 |
| Income security | 515 | 865 | 774 | 671 | 702 | 694 |
| Veterans benefits/services | 200 | 274 | 302 | 325 | 377 | 416 |
| International Affairs | 53 | 72 | 69 | 72 | 45 | 48 |
| Net interest | 376 | 475 | 659 | 882 | 970 | 1,052 |

FY2026 individual income tax receipts rose 7.1% while corporation tax receipts fell 15.6%; these are collections, not corporate profits or payroll headcounts. Income composition, timing, deductions, tax rules and refunds can all matter. Customs duties were 3.21% of receipts, down from 3.72% in FY2025; exact CH-09 duty observations are reused, not a second competing series (see [trade chapter](../CH-09/README.md)). That is not a measure of statutory or realized tariff rates.

Social Security, Medicare, Health and net interest account for 65.1% of FY2026 net outlays compared with 59.7% in FY2019. These are budget *functions*, not mandatory versus discretionary budget authority. All MTS receipt categories and outlay functions are retained in the underlying evidence. Negative functional net outlays are possible because of offsetting receipts and subsidy re-estimates. FY2024 International Affairs was later revised in the FY2025 print; the table intentionally retains the original $72B.

![Federal revenue and expenditure composition](../../../figures/v2026.12/CH-11/02_budget_composition.svg)

![Federal interest and primary deficit](../../../figures/v2026.12/CH-11/03_interest_burden.svg)

## 2. Debt stock, financing and refinancing

Treasury securities issued under general financing authorities, MTS Table 6. Stocks at September 30 (USD trillion), not annual flows. November update from [Monthly Statement of Public Debt (MSPD), Nov 30 2026, Table I](https://fiscaldata.treasury.gov/static-data/published-reports/mspd-entire/MonthlyStatementPublicDebt_Entire_202611.pdf).

| Fiscal year end | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Held by public ($T) | 16.809 | 21.019 | 22.283 | 24.299 | 26.330 | 28.307 | 30.278 | 32.425 |
| Intragovernmental ($T) | 5.910 | 5.926 | 6.146 | 6.630 | 6.837 | 7.157 | 7.360 | 7.747 |
| Gross Treasury securities ($T) | 22.719 | 26.945 | 28.429 | 30.929 | 33.167 | 35.465 | 37.638 | 40.172 |
| Public debt / FY GDP (%) | 79.0 | 98.5 | 96.6 | 95.0 | 96.1 | 97.6 | 99.3 | 100.5 |
| Gross / FY GDP (%) | 106.7 | 126.3 | 123.3 | 121.0 | 121.0 | 122.2 | 123.5 | 124.6 |

November 30 MSPD: gross $40.906044T, public-held $33.083223T, intragovernmental $7.822821T. November MTS Table 6 displays intragovernmental holdings of $7.782821T which, with its public-held figure, is $40.001B below its stated gross. MSPD Table I reconciles; use its values for November and record the publisher discrepancy, not a silently repaired MTS cell. September data agree to the rounding unit. These stocks exclude agency-issued debt; gross and public-held cannot be added. The debt stock includes borrowing to finance other items, such as cash balance changes, so changes in outstanding debt do not have to equal the budget deficit.

![Treasury debt stock and GDP ratios](../../../figures/v2026.12/CH-11/04_debt_stock.svg)

Marketable debt held by public from MSPD Table I, matched November 30 snapshots (USD trillion).

| Instrument | Nov 2024 | Nov 2025 | Nov 2026 |
|---|---:|---:|---:|
| Bills | 6.389 | 6.723 | 7.608 |
| Notes | 14.404 | 15.493 | 16.417 |
| Bonds | 4.751 | 5.189 | 5.580 |
| TIPS | 2.053 | 2.101 | 2.190 |
| Floating-rate notes | 0.606 | 0.672 | 0.683 |
| Total marketable | 28.204 | 30.178 | 32.477 |
| Bill share (%) | 22.7 | 22.3 | 23.4 |

Sources: [Nov 2024 MSPD](https://fiscaldata.treasury.gov/static-data/published-reports/mspd-entire/MonthlyStatementPublicDebt_Entire_202411.pdf), [Nov 2025 MSPD](https://fiscaldata.treasury.gov/static-data/published-reports/mspd-entire/MonthlyStatementPublicDebt_Entire_202511.pdf), [Nov 2026 MSPD](https://fiscaldata.treasury.gov/static-data/published-reports/mspd-entire/MonthlyStatementPublicDebt_Entire_202611.pdf). Bills are short-duration instruments but not all securities maturing within one year. Treasury's [November refunding materials](https://home.treasury.gov/system/files/221/CombinedChargesforArchivesQ42026.pdf) report weighted average maturity of marketable debt of 69.1 months on Nov 2, compared with 70.0 months on July 31. The [November 2026 JEC debt update](https://www.jec.senate.gov/wp-content/uploads/Monthly-Debt-Update-PDF.pdf) reports about 33% of public-held marketable debt maturing within 12 months at FY2026 Q4. These are direct measures of maturity, not the proportion of floating-rate debt.

[Treasury average interest rates](https://fiscaldata.treasury.gov/datasets/average-interest-rates-treasury-securities/average-interest-rates-on-u-s-treasury-securities), Dec 4 update: November total marketable average 3.625%, bills 4.101%, notes 3.451%, bonds 3.495%, TIPS 1.243% and floating-rate notes 4.293%. The JEC's October comparison reports 1.455% (2021), 3.393% (2025), 3.570% (2026). Accepted CH-10 November 10-year Treasury market yield was 4.97%; the stock-average contractual rate is different from current marginal funding cost. Higher yields can increase servicing costs gradually as debt rolls, depending on maturity, inflation compensation, issuance mix and future yields. TIPS coupon does not capture total inflation-adjusted financing expense.

![Debt instrument mix and average rates](../../../figures/v2026.12/CH-11/06_debt_funding.svg)

## 3. Opening FY2027: compare the same months, not annualized run rates

October–November only, nominal USD billions. November MTS Table 9; latest two periods both drawn from December 10, 2026 release.

| First two fiscal months | FY2023 | FY2024 | FY2025 | FY2026 | FY2027 |
|---|---:|---:|---:|---:|---:|
| Receipts | 570.6 | 678.3 | 628.5 | 740.4 | 726.0 |
| Outlays | 907.0 | 1,058.8 | 1,252.7 | 1,198.0 | 1,312.7 |
| Deficit | 336.4 | 380.6 | 624.2 | 457.6 | 586.6 |
| Net interest | 90.3 | 147.8 | 159.7 | 178.7 | 210.2 |
| Primary deficit | 246.1 | 232.8 | 464.5 | 278.9 | 376.4 |
| Defense | 138.3 | 157.5 | 179.1 | 165.4 | 205.6 |
| Social Security | 208.6 | 233.6 | 249.6 | 268.1 | 284.8 |
| International Affairs | 14.5 | 13.1 | 11.2 | 24.9 | 8.0 |

The first two months' deficit rose $129.0B YoY as spending rose and receipts fell; net interest increased $31.5B. CH-09 monthly customs receipts sum to $39.1B vs $62.1B a year before (refund-adjusted). Tax timing and shifted payment dates matter. The [CBO November monthly review](https://www.cbo.gov/publication/61987) identifies a roughly $20B Foreign Military Sales accounting anomaly in November 2025 that largely reversed in December 2025. Do not interpret the raw two-month International Affairs change as a like-for-like foreign aid reduction. Fiscal year 2027 is incomplete. The monthly table also preserves the 12 monthly FY2026 totals, including recurring April receipt seasonality, separately from the FY2027 opening months.

![Fiscal year 2027 opening two months](../../../figures/v2026.12/CH-11/05_fy27_opening.svg)

## 4. State and local fiscal exposure

State and local governments are a separate national accounting sector. BEA [NIPA Table 3.3](https://fred.stlouisfed.org/release/tables?eid=5337&rid=53), Dec 23, 2026 displayed vintage; quarterly **seasonally adjusted annual rates**, nominal USD billions, not dollars transacted in that quarter.

| Measure | 2025 Q3 | 2026 Q2 | 2026 Q3 |
|---|---:|---:|---:|
| Current receipts | 4,104.2 | 4,245.5 | 4,278.1 |
| Current expenditures | 4,346.6 | 4,579.3 | 4,644.2 |
| Net saving | -242.3 | -333.8 | -366.1 |
| Current tax receipts | 2,675.5 | 2,793.6 | 2,817.6 |
| Federal grants-in-aid | 1,000.1 | 1,026.3 | 1,023.8 |
| Property tax | 792.3 | 815.5 | 826.2 |
| Total receipts (incl. capital) | 4,219.1 | 4,370.9 | 4,452.2 |
| Total expenditure (incl. capital) | 4,580.5 | 4,821.4 | 4,890.4 |
| Net lending (+)/borrowing (−) | -361.4 | -450.5 | -438.2 |
| Gross government investment | 646.9 | 675.5 | 688.9 |

Historical quarterly [expenditure](https://fred.stlouisfed.org/data/SLEXPND), [net saving](https://fred.stlouisfed.org/data/SLDEF), [tax receipts](https://fred.stlouisfed.org/data/W070RC1Q027SBEA) and [grants](https://fred.stlouisfed.org/data/FGSL) run from 2019; derived current receipts = current expenditure + net saving at the same vintage. FGSL was last updated Oct 29 and matches the December table's three latest anchors. Q3 2026 federal grants were 23.9% of current receipts. Net saving is not a budget-compliance deficit: accrual concepts, pension accounting, capital transactions and government-specific fiscal calendars differ. Federal grants must be eliminated when consolidating federal and state/local government accounts.

[Federal Reserve Financial Accounts, Dec 10, 2026](https://www.federalreserve.gov/releases/z1/20261210/html/recent_developments.htm): combined state/local government debt was about $3.3T in Q4 2022, $3.4T Q4 2024, $3.6T Q4 2025 and $3.7T Q3 2026 (rounded SA stocks). The [Census 2024 state/local annual survey](https://www.census.gov/data/developers/data-sets/govslocalfin.html) was released July 30, 2026. Its combined FY2023 revenue was $4.847T vs $4.737T FY2022 ([GS00LOCALFIN](https://data.census.gov/table/GOVSLOCALFINTIMESERIES.GS00LOCALFIN?nkd=time~2023)); FY2023 federal intergovernmental revenue $1.240T and own-source general revenue $3.388T. The combined level consolidates intergovernmental transfers; separately published state and local levels are not additive. The exact FY2024 numerical extract was not verified in the accessible primary table. It is blank, not zero; Census reporting fiscal reference years differ from federal FY and NIPA.

![Combined state/local finance](../../../figures/v2026.12/CH-11/07_state_local.svg)

## 5. Overseas spending: separate the definitions

| Measure | FY2022 | FY2023 | FY2024 | FY2025 | FY2026 |
|---|---:|---:|---:|---:|---:|
| Foreign aid disbursements (2025 USD B; July 2026 extract) | 81.9 | 85.1 | 73.5 | 47.3 | incomplete |
| Nominal aid disbursements (USD B; July 2026 extract) | — | — | 71.6 | 47.3 | incomplete |
| Foreign aid obligations (publisher inflation-adjusted USD B; Dec extract) | 86.6 | 105.3 | 88.0 | 48.3 | 6.8 preliminary |
| MTS International Affairs function (nominal USD B) | 71.7 | 69.3 | 72.0 | 45.2 | 48.0 |

Sources: [ForeignAssistance.gov](https://foreignassistance.gov/), dated July 1, 2026 extract reproduced as selected numeric facts from [Pew July 21 disbursements](https://www.pewresearch.org/chart/in-trumps-second-term-u-s-foreign-assistance-has-dropped-off-sharply/) and [nominal fiscal-year program totals](https://www.pewresearch.org/chart/what-u-s-foreign-aid-money-is-used-for/); [USAFacts December 2 obligations display](https://usafacts.org/answers/how-much-foreign-aid-does-the-us-provide/country/united-states/), underlying State Department/USAID data; and dated Treasury MTS Table 9. USAFacts' inflation base year was not independently verified; no cross-series real-dollar subtraction or obligations/disbursements ratio. Primary dashboard headline for FY2025 obligations was about $48B, rounded. FY2026 obligation reporting is incomplete and disbursements through July 1 were only a partial-year extraction ($7.0B in 2025 dollars); neither establishes final FY2026 assistance.

FY2025 nominal aid disbursements ($47.3B) amounted to 0.68% of the MTS FY2025 net budget outlays, a **scale comparison**, independently consistent with USAFacts' 0.68% using OMB spending. Obligations are commitments, not dollars already disbursed; cash disbursements may pay prior-year commitments. International Affairs net outlays include programs beyond foreign assistance and may exclude assistance classified under other functions. Defense operations abroad, diplomatic/security operations, commercial contracts, and private transfers are not captured by one aid measure. Do not add these measures, infer all overseas spending from foreign assistance, or conflate aid with BOP private transfers or imports (CH-09 and forthcoming CH-12).

The [USAspending analyst guide](https://www.usaspending.gov/federal-spending-guide) distinguishes recipient address from primary place of performance. To measure geographically foreign federal awards, retrieve prime contract D1 and assistance D2 **transactions** from [custom award data](https://www.usaspending.gov/download_center/custom_award_data), filter action dates to federal FY, scope primary place of performance to non-US countries, sum net federal action obligations (including deobligations), count missing/unassigned geographic records separately, and freeze the extract date/hash. Do not add subawards to prime awards or transform award obligations into cash outlays. An archived cutoff-consistent foreign-place-of-performance transaction extract is not verified here; FY2019–26 rows are explicitly unavailable. Even once available, award coverage will not equal all government operations abroad.

![Foreign aid disbursements and international affairs outlays](../../../figures/v2026.12/CH-11/08_foreign_assistance.svg)

## 6. Conditional CBO baseline—not actuals and not the chapter's forecast

[CBO February 11, 2026 Budget and Economic Outlook](https://www.cbo.gov/publication/61882), Table 1-1, legislation through January 14. Federal fiscal year projections in percent of GDP (unadjusted for payment timing; deficit as positive magnitude). Full annual baseline 2026–36 is frozen in the evidence pack.

| Projection | FY2026 | FY2027 | FY2030 | FY2036 |
|---|---:|---:|---:|---:|
| Revenues | 17.5 | 17.7 | 17.6 | 17.8 |
| Outlays | 23.3 | 23.3 | 23.5 | 24.4 |
| Total deficit | 5.8 | 5.7 | 5.9 | 6.7 |
| Primary deficit | 2.6 | 2.3 | 2.1 | 2.1 |
| Net interest | 3.3 | 3.3 | 3.8 | 4.6 |
| Public-held debt | 100.6 | 102.1 | 107.7 | 120.2 |

The projected FY2026 deficit was $1.853T vs the subsequent Treasury first print $1.992T (about $139B higher), reflecting a forecast miss, not a historical revision to the baseline. CBO's calendar and assumptions differ from the chapter's matched GDP ratios; the projected debt level ($32.095T) is also not the observed MTS debt stock. The baseline implies increasing interest share with debt accumulation even with a smaller primary deficit share; it is conditional on laws, growth, demographics, yields and spending. Future law and macro outturns may differ. The baseline is preserved for retrospective evaluation, not replaced with the latest actuals.

![Conditional CBO baseline](../../../figures/v2026.12/CH-11/09_cbo_baseline.svg)

## 7. Integration implications and gaps

- GDP scale (CH-01) and debt stocks must use matched FY windows; higher nominal GDP can coexist with a larger nominal deficit and higher debt/GDP. Labor/earnings (CH-03/04) and corporate activity (CH-07) should be examined alongside tax bases without inferring a causal tax bridge from collections.
- CH-09 net customs receipts are reused exactly, not equated to estimated tariff incidence, trade balance or imports. CH-10 GS10 is reused for the market-rate comparison, not applied to the entire debt stock.
- The federal budget is substantially modified cash (including accrual and federal credit-subsidy treatment). Treasury debt principal repayment is financing and not budget net interest. NIPA accrual-like government accounts and a consolidated federal financial statement are not directly additive to MTS or Census finance statistics.
- Track primary deficit/GDP, net interest/receipts, average and new-issue yields, maturity mix, federal grant dependence, real aid disbursements and annual baseline forecast errors in the next vintage. CH-12 will address international capital flows and foreign Treasury holdings separately.
- Deliberate gaps: statewide/municipality-specific fiscal health, precise FY2024 Census combined figures, cutoff-snapshot USAspending foreign obligations, complete FY2026 aid. Selected maturity and interest-rate observations rather than a reconstructed full daily curve. Do not fill these with unrelated proxies.

## Evidence and replay

- [Preflight](preflight.json), [series definitions](series.csv), [sources](sources.csv), [claims](claims.csv), [transforms](transforms.csv), [frozen facts](points.csv), [accepted parent series](shared_series.json), [manifest](bundle_manifest.json).
- [Rolling trajectory](../../../data/processed/v2026.12/CH-11/rolling_trajectory.csv) and [derived indicators](../../../data/processed/v2026.12/CH-11/derived_indicators.csv) retain exact periods, statuses and observation IDs; no forecast is used as an observed parent in arithmetic.
- Build without network: `python research/v2026.12/CH-11/build.py --out build/ch11-new`. Full offline replay: `python -m tools.replay_release v2026.12 --out build/replay-ch11-new --export`.
- Source release dates are exact where verified; historical MTS/MSPD conservative month-end/day bounds are documented in definitions. Secondary sources are references to selected factual numbers only, not copied chart assets or reports. No source file with uncertain redistribution rights is stored. Author review is not independent evidence approval.
