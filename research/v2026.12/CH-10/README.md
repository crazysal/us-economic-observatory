# CH-10 — Interest rates, banking and credit

**v2026.12 · cutoff December 26, 2026 Pacific · draft for maintainer review.** [Issue #16](https://github.com/crazysal/us-economic-observatory/issues/16).

Credit is not contracting across the board. Bank balance sheets and profits have expanded, but the price of borrowing has risen relative to pre-pandemic conditions, surveyed demand has weakened in several categories, and sensitivity to long-term rates remains material. Separate credit quantity, credit price, availability, asset quality and capital before relating these measures to investment (CH-07), property (CH-05), household purchasing power (CH-04) and the forthcoming fiscal chapter.

## 1. The cost of money and system liquidity

Matched **November monthly averages** (nominal rates unless marked real), percentage points for the spread. Historical series are the December 2026 displayed vintage, not a reconstruction of what was known each November.

| Indicator | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|
| Effective funds rate (%) | 1.55 | 3.78 | 5.33 | 4.64 | 3.88 | 3.88 |
| 2-year Treasury (%) | 1.61 | 4.50 | 4.88 | 4.26 | 3.55 | 4.68 |
| 10-year Treasury (%) | 1.81 | 3.89 | 4.50 | 4.36 | 4.09 | 4.97 |
| 10Y–2Y spread (pp) | +0.20 | -0.61 | -0.38 | +0.10 | +0.54 | +0.29 |
| 10-year TIPS real yield (%) | 0.17 | 1.52 | 2.20 | 2.03 | 1.83 | 2.77 |

Sources: [H.15/FEDFUNDS](https://fred.stlouisfed.org/data/FEDFUNDS), [GS2](https://fred.stlouisfed.org/data/GS2), [GS10](https://fred.stlouisfed.org/data/GS10), [FII10](https://fred.stlouisfed.org/data/FII10), December 1 data updates. The [December 9 FOMC decision](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm) raised the target range to **4.00–4.25%** effective December 10. [Implementation note](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a1.htm): interest on reserves 4.15%, overnight reverse repo offering rate 4.00%, primary credit 4.25%. These are administered rates; no December monthly effective rate was available at cutoff.

The 10-year nominal yield rose 88 bp from November 2025 while the effective funds rate was unchanged on that matched-month comparison. The 10-year real TIPS yield rose 94 bp. The November effective rate less trailing CPI-U SA inflation (exact accepted CH-04 series) was +0.15 pp; this is an **ex-post** proxy, not a measure of forward expected real policy rates. October 2025 CPI missingness propagates to the October 2026 proxy; no interpolation.

![Nominal rates, yield slope and real rate measures](../../../figures/v2026.12/CH-10/01_rate_regime.svg)

Selected mid-December Wednesday Federal Reserve balances from [H.4.1 dated December 17, 2026](https://www.federalreserve.gov/releases/h41/20261217/) and each year's archive, nominal USD trillions:

| Stock | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|
| Total Fed assets | 4.137 | 8.583 | 7.724 | 6.889 | 6.557 | 6.750 |
| Reserve balances | 1.631 | 3.171 | 3.477 | 3.237 | 2.934 | 2.919 |
| Total reverse repos | 0.264 | 2.551 | 1.124 | 0.522 | 0.332 | 0.339 |

A rise in consolidated assets does not mechanically imply greater reserve balances or commercial-bank credit. Total reverse repo liabilities include foreign official and other counterparties; not the NY Fed ON RRP facility balance alone. The historical peak within these selected December observations was 2021 for assets, 2022 for reverse repos. Last verified H.4.1 release Dec 17, not represented as a Dec 24 value.

![Federal Reserve balance sheet](../../../figures/v2026.12/CH-10/02_fed_liquidity.svg)

## 2. Credit growth and balance-sheet concentration

[H.8 December 18 release](https://www.federalreserve.gov/releases/h8/20261218/), matched November monthly averages, **SA nominal USD trillions**, all commercial banks including foreign-related institutions. This vintage was benchmarked through the September 2026 Call Report.

| Indicator | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 | YoY |
|---|---:|---:|---:|---:|---:|---:|---:|
| Loans and leases | 9.99 | 11.88 | 12.27 | 12.56 | 13.24 | 14.29 | +7.9% |
| Deposits | 13.15 | 17.74 | 17.35 | 17.85 | 18.51 | 19.89 | +7.5% |
| Commercial & industrial loans | 2.37 | 2.79 | 2.77 | 2.79 | 2.70 | 3.02 | +11.8% |
| CRE loans | 2.29 | 2.80 | 2.96 | 3.00 | 3.05 | 3.17 | +4.0% |
| Consumer loans | 1.58 | 1.83 | 1.91 | 1.92 | 1.85 | 1.94 | +4.7% |

Loans to nondepository financial institutions (NDFIs) increased from $1.794T to $2.138T (+19.2% YoY). This category includes multiple financial intermediaries; it cannot be attributed entirely to private credit or specific technology investments. H.8 lending balances measure outstanding credit, not new loan originations or commitments. The growth of C&I and NDFI books alongside weaker survey demand is consistent with differences in measurement and timing; not proof of a causal link to AI CapEx.

![Bank balance growth](../../../figures/v2026.12/CH-10/03_bank_balances.svg)

November 2026 same-cohort H.8 ratios (tables 6 and 8):

| Metric | Largest 25 domestic banks | Other domestic banks |
|---|---:|---:|
| Loans, $T | 8.04 | 4.77 |
| CRE, $T | 0.94 | 2.10 |
| CRE / loans | 11.7% | 44.0% |
| CRE / assets | 6.0% | 30.2% |
| Loans / deposits | 64.0% | 83.6% |
| NDFI loans / loans | 17.2% | 4.2% |

Small domestic banks means all domestically chartered banks outside the largest 25 ranked by domestic assets at the prior Call Report benchmark; not a fixed panel or a formal regional-bank category. Foreign-related banks are excluded from these two groups; do not sum to the all-bank aggregate. Higher CRE concentration does not itself imply greater delinquency or lower risk-weighted capital. The CH-05 CRE series is NSA; the new H.8 panel is SA for same-adjustment ratios, not a revision or replacement of CH-05.

![Concentration by domestic bank cohort](../../../figures/v2026.12/CH-10/04_bank_concentration.svg)

## 3. Banking earnings, capital and credit quality

[FDIC Q3 2026 statement and data charts](https://www.fdic.gov/news/speeches/2026/fdic-quarterly-banking-profile-third-quarter-2026) (Nov 24, [FDIC release](https://content.govdelivery.com/accounts/USFDIC/bulletins/4333b7d)). Matched Q3, FDIC-insured commercial banks and savings institutions, not the H.8 universe.

| Indicator | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|
| Net income, quarterly $B | 57.3 | 71.6 | 68.3 | 65.3 | 79.3 | 84.8 |
| Return on assets, annualized % | 1.25 | 1.21 | 1.17 | 1.09 | 1.27 | 1.28 |
| Net interest margin, annualized % | 3.35 | 3.14 | 3.30 | 3.23 | 3.34 | 3.39 |
| Loans YoY (%) | 4.6 | 9.9 | 2.9 | 2.2 | 4.7 | 7.5 |
| Past-due/nonaccrual (30+ days, %) | 1.53 | 1.23 | 1.36 | 1.54 | 1.50 | 1.46 |
| Net charge-off rate (%) | 0.51 | 0.26 | 0.51 | 0.67 | 0.61 | 0.55 |
| Allowance / noncurrent loans (%) | 131.0 | 214.9 | 209.9 | 184.8 | 178.4 | 169.3 |
| Problem banks (count, not failures) | 55 | 42 | 44 | 68 | 57 | 39 |

Net income was up 7.0% YoY but down 5.9% QoQ, from $90.1B in Q2. NIM rose 7 bp QoQ, with the Q3 net interest margin 3.02% among banks above $250B versus 4.03% at $1–10B banks. Q3 provisions were $20.65B and allowance/loans 1.58%; deposit balances rose $163.3B during Q3, the ninth consecutive quarter of growth. The FDIC notes estimated uninsured deposits accounted for most Q3 growth. Profits/ROA/NIM are profitability measures, not risk-weighted capital ratios.

![Bank profitability](../../../figures/v2026.12/CH-10/05_bank_profitability.svg)

**Unrealized** loss magnitude on AFS and HTM securities rose from $326.7B in Q2 2026 to $486.0B in Q3, versus the original Q3 2025 print of $337.1B. The Q3/Q2 earnings bridge records a **change** in realized securities gains and losses of -$8.48B; it is not the total realized loss in that quarter. Net charge-offs are realized loan-credit losses net of recoveries, distinct again. Do not add a mark-to-market stock to either flow. The original Q3 prints for 2022–25 ([2022](https://content.govdelivery.com/accounts/USFDIC/bulletins/33adf16), [2023](https://content.govdelivery.com/accounts/USFDIC/bulletins/37d5a51), [2024](https://www.fdic.gov/quarterly-banking-profile/quarterly-banking-profile-third-quarter-2024#page=2), [2025](https://www.fdic.gov/media/185631#page=8)) are distinctly labeled because later vintages may revise their levels. The original dollar prints cannot establish the exact restated loss peak.

![Unrealized securities losses and credit quality](../../../figures/v2026.12/CH-10/06_asset_quality.svg)

The [November 2026 Financial Stability Report](https://www.federalreserve.gov/publications/2026-november-financial-stability-report-leverage-in-the-financial-sector.htm) supplies actual risk-weighted capitalization: Q2 2026 CET1 ratios were 12.35% for GSIBs, 12.01% for large non-GSIBs above $100B and 13.29% for other BHCs. These are bank holding / intermediate holding companies with a substantial U.S. commercial banking presence. FSR figure 4.3 uninsured deposits were 26.85% of total assets, wholesale funding 18.52%; compare with Q2 2022 at 30.29% and 11.93%, respectively. Wholesale funding is not necessarily disjoint from uninsured deposits. A lower uninsured share does not eliminate refinancing and funding risk. Source: [FSR accessibility tables](https://www.federalreserve.gov/publications/2026-november-financial-stability-report-accessibility-tables.htm), figures 3.1 and 4.3, latest Q2.

![Risk-based capital and funding](../../../figures/v2026.12/CH-10/07_capital_funding.svg)

## 4. Loan standards, demand and CRE

[October 2026 SLOOS, published Nov 2](https://www.federalreserve.gov/data/sloos/sloos-202610.htm) covers changes over the preceding three months (generally Q3); net percent of reporting domestic banks, not a lending-weighted share. 61 domestic respondents. Each survey observation is mapped from FRED survey-quarter dating to the preceding reference quarter.

| Matched Q3 conditions | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|
| C&I tightening, large/midsize firms | +5.4 | +39.1 | +33.9 | 0.0 | +6.5 | +1.7 |
| C&I tightening, small firms | +5.6 | +31.8 | +30.4 | +13.3 | +8.3 | +5.1 |
| C&I stronger demand, large/midsize | -21.6 | -8.8 | -30.5 | -21.3 | +11.5 | -11.7 |
| C&I stronger demand, small firms | -16.9 | -21.9 | -49.1 | -18.6 | -1.7 | -11.9 |
| Nonfarm nonresidential CRE tightening | +10.7 | +52.9 | +67.2 | +16.4 | +3.3 | +8.8 |
| Nonfarm nonresidential CRE stronger demand | 0.0 | -45.6 | -50.0 | -9.8 | +10.0 | -10.5 |

Firm size is annual sales (threshold $50M), not bank asset size. October survey reported net tightening across CRE categories and weaker demand; C&I tightening markedly below 2022–23, but demand readings turned negative. The special survey questions describe tightening for NDFI loans despite outstanding balances expanding. Existing stocks may grow while marginal conditions change, and changes in financing demand are not directly causal estimates.

![Lending standards and demand](../../../figures/v2026.12/CH-10/08_lending_standards.svg)

FDIC chart 10 Q3 2026 non-owner-occupied nonfarm nonresidential CRE PDNA was 2.78% for >$250B, 2.38% for $100–250B, 0.95% for $10–100B, 1.12% for $1–10B and 1.38% for <$1B banks. In the largest cohort it reached 4.99% in Q3 2024. This shows both improvement and remaining elevation compared with 2019 (0.61%). The broad commercial-bank CRE delinquency series already accepted in CH-05 was 1.48% in Q3 2026. Do not multiply FDIC size-bucket delinquency by H.8 top-25/other loan balances: scopes and dates differ. CRE concentration and delinquency should remain separate risk markers.

![CRE loan performance](../../../figures/v2026.12/CH-10/09_cre_quality.svg)

## 5. Household credit transmission

[G.19 December 7 release](https://www.federalreserve.gov/releases/g19/20261207/), outstanding consumer credit **excluding real-estate-secured loans**, nominal SA, matched October:

| Credit stock, $T | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 prelim. |
|---|---:|---:|---:|---:|---:|---:|
| Total | 4.164 | 4.812 | 4.969 | 5.072 | 5.080 | 5.224 |
| Revolving | 1.087 | 1.167 | 1.282 | 1.352 | 1.317 | 1.361 |
| Nonrevolving | 3.076 | 3.645 | 3.687 | 3.719 | 3.763 | 3.863 |

October annualized monthly growth +1.4% overall, -2.6% revolving and +2.8% nonrevolving, not YoY. At the latest August commercial bank terms survey, all-card account rates 21.19%, interest-assessed accounts 22.36%, 48-month new auto loans 7.47%. The most recent accepted CH-05 [Freddie Mac PMMS](https://www.freddiemac.com/pmms) 30-year fixed quote was 7.21% for the week ending Dec 24. Existing fixed-rate debt service need not change immediately with new-borrower rates.

![Consumer credit and borrowing terms](../../../figures/v2026.12/CH-10/10_consumer_credit.svg)

Accepted CH-04 Q3 household debt service / disposable personal income 11.07% vs 11.65% in Q3 2019; consumer debt service 5.25% vs 5.75%. NY Fed CCP total household debt $19.105T in Q3 2026, broader than G.19. Bank card delinquency 2.83% (30+ days or nonaccrual, SA) vs 2.60% in 2019; Q3 NY Fed card serious delinquency transition 6.87% vs 5.16% in 2019 and auto 3.02% vs 2.34%. NY Fed flows are annualized transitions to 90+ days, not outstanding balance delinquency rates. Student-loan repayment and reporting disruptions in 2020–24 and resumption in 2025 affect comparisons. New credit prices, aggregate debt-service capacity and stress in revolving borrowers all convey different information.

![Household stress](../../../figures/v2026.12/CH-10/11_household_stress.svg)

## 6. Integration and next release

- **Quantity:** bank balance sheets expand. Track matched YoY H.8 loan/deposit stocks, C&I and NDFI lending plus loan/deposit ratios; compare nominal flows with CH-01/07, without imputing who received credit.
- **Price and duration:** 2Y/10Y yields, TIPS, loan terms, reserve balances and securities losses matter alongside the policy rate. Compare duration-sensitive housing and financing measures (CH-05) and fiscal interest (CH-11), not an inferred causal elasticity.
- **Distribution:** track FDIC size-specific NIM, selected CRE PDNA, H.8 concentration and FSR CET1/funding separately. Aggregate profitability does not eliminate portfolio risk.
- **Borrower condition:** reuse CH-04 household DSR, credit panel and delinquency, CH-05 CRE/PMMS. Preserve exact atomic IDs and parent manifests; no re-extraction of accepted definitions.
- **Update cadence:** monthly H.15/H.8/G.19; weekly H.4.1; quarterly FDIC/SLOOS/NY Fed/FSR when released. For a later vintage, freeze each actual release date and maintain both as-published and restated history. Do not overwrite this capture. The replayable long-form observations, compact matched anchors and lineage-linked derived indicators are suitable for further export/dashboard work.

### Coverage and limits

The primary FDIC statement's accessible historical tables were consulted via an indexed mirror of the agency page; original official URLs retained as provenance. Chart 7's accessibility header appears reversed relative to its dollar loss/asset scale; the two ratio columns are deliberately not captured. Q3 2022–25 unrealized dollars are original issue prints rather than current restatements. No direct individual-bank Call Report extraction, bank-level stress test, deposit run model, probability-of-default estimate, risk-adjusted return or lending causality is asserted. FSR CET1 is genuinely risk-weighted, not ROA relabeled as such.

G.19 total/nonrevolving FRED text retrieval ends April 2026 despite release metadata covering October; use the dated Dec 7 release for June, August, September and October at its published precision (May and July unavailable here). The October anchors are complete. No missing month is imputed. Card/auto term surveys last reported August; 2026 Q4 FDIC, SLOOS for Q4 conditions or full 2026 annual values are outside cutoff. All raw external reports remain linked, only numeric observations frozen. Published facts may be revised.

### Reproduce

```sh
python research/v2026.12/CH-10/build.py --out build/ch10-review
python -m tools.replay_release v2026.12 --out build/replay-ch10 --export
```

The chapter rebuilds exact shared CH-04/05 observations, validates/freezes/verifies its bundle, produces two CSV review tables and eleven standalone SVGs. See [claims.csv](claims.csv), [definitions.json](definitions.json), [sources.csv](sources.csv), [transforms.csv](transforms.csv), [validation.txt](validation.txt), [rolling trajectory](../../../data/processed/v2026.12/CH-10/rolling_trajectory.csv), and [derived indicators](../../../data/processed/v2026.12/CH-10/derived_indicators.csv). Author review is not independent or maintainer approval.
