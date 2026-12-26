# CH-03 — Employment, hiring and actual payrolls

**Run v2026.12 | cutoff December 26, 2026, Pacific | review draft.** Latest: November 2026 CES/CPS/CPI and state/metro payrolls; October 2026 JOLTS; September-quarter ECI and recent graduates; June 2026 QCEW employment and Q2 wages; May 2025 occupational estimates.

## 1. The aggregate job market is expanding slowly, not contracting broadly

| November (same-month comparison, SA unless noted) | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|
| Total nonfarm payroll jobs, m | 151.67 | 154.24 | 156.70 | 158.08 | 158.45 | 159.21 |
| Private payroll jobs, m | 128.96 | 131.86 | 133.67 | 134.58 | 135.09 | 135.89 |
| Information jobs, m | 2.89 | 3.12 | 2.96 | 2.89 | 2.85 | 2.74 |
| Computer systems design jobs, m | 2.22 | 2.48 | 2.45 | 2.43 | 2.38 | 2.35 |
| Professional/business service jobs, m | 21.49 | 22.79 | 22.66 | 22.50 | 22.39 | 22.59 |
| Private education/health jobs, m | 24.39 | 24.73 | 25.85 | 26.87 | 27.59 | 28.07 |
| Civilian labor force, m | 164.50 | 164.40 | 168.09 | 168.25 | 171.54 | 170.51 |
| Household employment, m | 158.63 | 158.48 | 161.86 | 161.16 | 163.76 | 163.64 |
| Civilian population age 16+, m (NSA) | 260.02 | 264.71 | 267.82 | 269.46 | 274.63 | 275.80 |
| U-3 unemployment, % | 3.6 | 3.6 | 3.7 | 4.2 | 4.5 | 4.0 |
| U-6 underutilization, % | 6.8 | 6.7 | 7.0 | 7.7 | 8.7 | 7.5 |
| Labor force participation, % | 63.3 | 62.1 | 62.8 | 62.4 | 62.5 | 61.8 |
| Employment/population, % | 61.0 | 59.9 | 60.4 | 59.8 | 59.6 | 59.3 |
| Prime-age (25–54) employment/population, % | 80.3 | 79.8 | 80.8 | 80.5 | 80.6 | 80.7 |

Source: [BLS December 4 Employment Situation](https://www.bls.gov/news.release/archives/empsit_12042026.htm), FRED [PAYEMS](https://fred.stlouisfed.org/data/PAYEMS), [CPS CE16OV](https://fred.stlouisfed.org/data/CE16OV) and [exact series register](series.csv). Earlier months are restated in the December 2026 display, not their originally published vintages.

**November payrolls lost 6,000 jobs in the month but gained 760,000 year over year (+0.48%).** Three-month net gains averaged 47,000/month. This is materially slower than the post-reopening years, not proof of a national recession. The establishment and household surveys have different universes: payroll jobs include multiple jobholding and exclude most self-employment; household employment counts people. November 2026 household employment was 123,000 lower than a year earlier, while the measured labor force was 1.036m lower. The falling unemployment rate therefore cannot by itself demonstrate strong hiring. CPS population controls can introduce discontinuities; these changes cannot identify migration, exits, or cohort flows. Population-adjusted and prime-age indicators are more informative: the overall employment/population ratio is 1.7 percentage points below November 2019, while its prime-age counterpart is 0.4 pp higher. Composition and aging are plausible contributors, not estimated causal effects.

[Payroll momentum](../../../figures/v2026.12/CH-03/01_payroll_momentum.svg) · [Household slack](../../../figures/v2026.12/CH-03/03_household_slack.svg)

## 2. Net payrolls conceal sector divergence

Private education/health added 482,000 jobs over November 2025–26, about 63% of the total net increase. Professional/business services added 197,000, construction 93,000, manufacturing 104,000 and trade/transport/utilities 120,000. Information lost 109,000, financial activities 103,000, government 42,000 and leisure/hospitality 14,000. Other services plus rounding/independent seasonal adjustment account for the remaining 30,000 jobs after the displayed sectors. These are net changes, not gross hiring or layoffs.

The original discussion's claim that Information jobs were approximately 2.73m in October 2026 is directionally correct: the December vintage gives **2.738m, −4.03% YoY**, not −4.2%. November was 2.739m, down 376,000 (−12.1%) from the November 2022 peak in this 2010–26 panel and 146,000 below November 2019. Computer systems design and related services (a subset of professional/business services) was down 5.3% from November 2022 but remained 6.0% above November 2019. This matters: NAICS Information (51) includes publishing, telecommunications, broadcasting, computing infrastructure and other activities; software jobs also exist outside it. Professional services and Information must not be treated as an exhaustive or interchangeable technology sector.

Sources: [BLS Employment Situation, Table B-1](https://www.bls.gov/news.release/archives/empsit_12042026.htm), [Information](https://fred.stlouisfed.org/data/USINFO), [computer systems design](https://fred.stlouisfed.org/data/CES6054150001). Full sector contributions: [sector_changes.csv](../../../data/processed/v2026.12/CH-03/sector_changes.csv). [Industry divergence chart](../../../figures/v2026.12/CH-03/02_industry_divergence.svg).

## 3. Hiring slowed more than aggregate layoffs rose

| October (SA, unless indicated) | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|
| Open positions, m | 7.29 | 10.45 | 8.58 | 7.38 | 7.17 | 7.74 |
| Hires in month, m | 5.78 | 6.15 | 5.77 | 5.23 | 5.18 | 5.37 |
| Quits in month, m | 3.45 | 3.96 | 3.57 | 3.22 | 2.98 | 3.30 |
| Layoffs/discharges in month, m | 1.82 | 1.55 | 1.62 | 1.65 | 1.89 | 1.57 |
| Hires rate, % | 3.8 | 4.0 | 3.7 | 3.3 | 3.3 | 3.4 |
| Quits rate, % | 2.3 | 2.6 | 2.3 | 2.0 | 1.9 | 2.1 |
| Layoffs/discharges rate, % | 1.2 | 1.0 | 1.0 | 1.0 | 1.2 | 1.0 |

Source: [BLS December 1 JOLTS](https://www.bls.gov/news.release/archives/jolts_12012026.htm), [FRED JOLTS hires](https://fred.stlouisfed.org/data/JTSHIL) and [openings](https://fred.stlouisfed.org/data/JTSJOL). October 2026 preliminary. JOLTS openings measure the last business day; hires, quits, layoffs and other separations count gross events over the month. Openings divided by October CPS unemployment were 1.09; the equivalent October 2025 ratio is unavailable because there was no CPS survey. Openings need not match job seekers in skills, wages or geography.

A 12-month mean through October 2026 makes the distinction sharper:

| National, SA monthly average | Oct 2019 window | Oct 2022 window | Oct 2025 window | Oct 2026 window |
|---|---:|---:|---:|---:|
| Openings, m | 7.28 | 11.29 | 7.20 | 7.21 |
| Hires, m | 5.82 | 6.52 | 5.26 | 5.26 |
| Quits, m | 3.50 | 4.26 | 3.15 | 3.16 |
| Layoffs/discharges, m | 1.82 | 1.45 | 1.78 | 1.71 |
| Information openings, k (NSA) | 140.1 | 237.7 | 123.1 | 86.4 |
| Information hires, k (NSA) | 94.7 | 107.8 | 73.9 | 80.4 |
| Information layoffs/discharges, k (NSA) | 37.2 | 36.0 | 35.8 | 50.1 |

Each window runs November of the previous year through October of its label. The national 12-month hires rate was roughly 3.3%, below 3.9% in the 2019 window; layoffs rate was about 1.1% versus 1.2%. Information diverges: average monthly openings fell about 30% YoY, layoffs/discharges rose about 40%, but gross hires recovered about 9% from the preceding depressed window. Professional/business services average hires were 991k/month, down from 1.287m in the 2022 window. A tighter matching/replacement market is consistent with these data; a uniform wave of realized layoffs across the whole US is not.

Long-term unemployment adds another dimension: in November 2026, 28.0% of unemployed persons had been unemployed 27 weeks or longer, versus 24.4% in November 2025 and 20.5% in November 2019 ([BLS/FRED](https://fred.stlouisfed.org/data/LNS13025703)). This is a share of unemployed people, not the unemployment rate.

[National turnover chart](../../../figures/v2026.12/CH-03/04_turnover.svg) · [Information turnover chart](../../../figures/v2026.12/CH-03/09_information_turnover.svg). Information: [openings](https://fred.stlouisfed.org/data/JTU5100JOL), [hires](https://fred.stlouisfed.org/data/JTU5100HIL), [layoffs](https://fred.stlouisfed.org/data/JTU5100LDL). The Information subset is NSA; only matched windows are used.

## 4. Announced cuts are not realized layoffs; occupational demand is not industry payroll

| Challenger announced cuts, Jan–Nov | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|
| Technology | 80,978 | 163,562 | 130,701 | 153,536 | 178,450 |
| All industries | 320,173 | 686,860 | 722,566 | 1,170,821 | 692,510 |

Sources: Challenger November [2023](https://www.challengergray.com/wp-content/uploads/2023/12/Challenger-Report-November-23-1.pdf), [2025](https://www.challengergray.com/wp-content/uploads/2026/01/Challenger-Report-November-2025.pdf), [2026](https://www.challengergray.com/blog/challenger-report-november-2026-job-cut-plans-rise-71/) reports, using matched year-to-date comparative counts. Technology announcements are up 16.2% YoY, but all-industry announcements are down 40.9%. This validates sector concentration without repeating incompatible global versus US tech trackers. Challenger tracks U.S.-based employers' announcements, not realized layoffs within US borders; some announced jobs may be overseas, delayed or canceled. Its Technology category is not BLS NAICS Information. Do not add the counts to JOLTS or convert them into a layoff rate. [Announced cuts chart](../../../figures/v2026.12/CH-03/08_announced_cuts.svg).

The BLS OEWS occupational series provides a separate employer-based measure:

| Occupation (estimated wage/salary jobs) | US May 2022 | US May 2025 | San Jose MSA May 2024 | San Jose MSA May 2025 |
|---|---:|---:|---:|---:|
| Computer and mathematical | 5,003,910 | 5,260,110 | 156,290 | 149,970 |
| Software developers | 1,534,790 | 1,687,890 | 90,280 | 87,350 |
| Data scientists | 159,630 | 262,440 | 6,570 | 6,060 |

National software developer estimates increased 10.0% between May 2022 and May 2025, while San Jose decreased 3.2% between May 2024 and May 2025. Data scientist estimates nationally increased 64.4% over 2022–25 versus a 7.8% decline in San Jose in 2024–25. These are different intervals and overlapping survey panels, not exact job-flow estimates. The national broad computer/math category was 4.553m in May 2019, but classification and estimation changes limit exact 2019 comparisons; more granular 2019 SOC series are not backfilled. No May 2026 estimates were available at the cutoff. The evidence rejects the stronger claim that employment across all US technology occupations has already been shown to collapse.

Sources: [BLS 2022 OEWS](https://www.bls.gov/news.release/archives/ocwage_04252023.htm), [May 2025 Table 1](https://www.bls.gov/news.release/ocwage.t01.htm), [San Jose May 2024](https://www.bls.gov/regions/west/news-release/2025/occupationalemploymentandwages_sanjose_20250501.htm), [San Jose May 2025](https://www.bls.gov/regions/west/news-release/2026/occupationalemploymentandwages_sanjose_20260709.htm). [Occupational chart](../../../figures/v2026.12/CH-03/07_occupational_jobs.svg).

## 5. Graduates and the entry pipeline

November 2026 unemployment among people aged 20–24 was 7.7%, improved from 8.3% a year earlier but above November 2019's 6.5% ([BLS/FRED age series](https://fred.stlouisfed.org/data/LNS14000036)). The [New York Fed's recent graduate tracker](https://www.newyorkfed.org/research/college-labor-market) gives Q3 2026 unemployment of **5.2%** and underemployment of **42.5%** for ages 22–27 with a college degree. Underemployment is employed graduates whose job does not typically require a degree; it is neither a count of unemployed nor a measure of skill mismatch specific to computer science. The tracker reported improved unemployment from the preceding quarter but persistent underemployment. Only the verified latest headline is frozen; historical interactive download was not accessible and has not been reconstructed.

This provides a labor-market backdrop to [CH-02](../CH-02/README.md)'s narrowing international enrollment funnel and OPT bulge. It does not identify foreign-born, visa-specific, newly graduated STEM or OPT job-finding rates. Neither this chapter nor CH-02 can infer OPT-to-H-1B conversion, visa-specific unemployment, or the future size of the cohort from aggregate labor indicators. Match longitudinal cohorts or suitable microdata before making those claims.

## 6. Compensation: nominal wage growth is not real purchasing power

| November, SA | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|
| Private hourly earnings, $ | 28.34 | 32.82 | 34.17 | 35.60 | 37.00 | 38.10 |
| Private weekly hours | 34.3 | 34.5 | 34.4 | 34.3 | 34.3 | 34.4 |
| CPI-U, 1982–84=100 | 257.879 | 298.786 | 308.148 | 316.528 | 325.063 | 337.196 |

Hourly earnings rose 2.97% YoY, but CPI-U rose 3.73%; simple CPI-adjusted earnings fell 0.73%. This uses the SA CPI index; the headline BLS YoY rate is NSA. Real hourly pay remains about 2.8% above November 2019. Nominal private weekly payroll proxy increased from $171.4bn to $178.1bn (+3.9%) in the past year, almost unchanged in CPI-adjusted terms. This proxy multiplies jobs, average hourly earnings and hours; it excludes benefits and must not be used as a substitute for BEA employee compensation or Treasury receipts. The Q3 ECI civilian total compensation index (fixed employment weights) rose 3.37% YoY, consistent with the BLS rounded 3.4% annual compensation change, while the private wage ECI rose about 3.1%. Averages can increase when lower-paid workers lose jobs and reflect industry composition.

Sources: [BLS CPI December 10](https://www.bls.gov/news.release/archives/cpi_12102026.htm), [ECI October 30](https://www.bls.gov/news.release/archives/eci_10302026.htm), [average hourly earnings](https://fred.stlouisfed.org/data/CES0500000003), [CPI-U](https://fred.stlouisfed.org/data/CPIAUCSL), [ECI total compensation](https://fred.stlouisfed.org/data/ECIALLCIV). [Pay and prices chart](../../../figures/v2026.12/CH-03/05_pay_and_prices.svg).

## 7. Geography: administrative payroll records and selected regional trajectories

| Area | Nov 2019 jobs (m) | Nov 2022 jobs (m) | Nov 2025 jobs (m) | Nov 2026 jobs (m) | Since Nov 2019 |
|---|---:|---:|---:|---:|---:|
| CA | 17.560 | 17.795 | 18.059 | 18.227 | +3.8% |
| TX | 12.916 | 13.700 | 14.307 | 14.525 | +12.5% |
| FL | 9.049 | 9.567 | 9.947 | 10.051 | +11.1% |
| NY | 9.813 | 9.617 | 9.957 | 9.948 | +1.4% |
| WA | 3.491 | 3.560 | 3.636 | 3.662 | +4.9% |
| AZ | 2.974 | 3.153 | 3.253 | 3.280 | +10.3% |
| NV | 1.437 | 1.509 | 1.598 | 1.624 | +13.0% |
| San Francisco MSA | 2.510 | 2.474 | 2.426 | 2.442 | −2.7% |
| San Jose MSA (NSA) | 1.167 | 1.172 | 1.172 | 1.198 | +2.6% |
| Seattle MSA | 2.106 | 2.109 | 2.122 | 2.139 | +1.6% |
| Austin MSA | 1.138 | 1.315 | 1.403 | 1.433 | +25.9% |

Source: BLS State and Metro Area Employment via FRED; exact IDs and area boundaries in [series.csv](series.csv). State and metro numbers are workplace payroll jobs, not resident workers, population-adjusted rates, housing demand, or cross-metro migration. San Jose SA table was inaccessible, so same-month NSA comparisons are used explicitly. California Information payrolls fell from 613,100 November 2022 to 508,700 November 2026 (−17.0%), even as total state payrolls rose. [California Information](https://fred.stlouisfed.org/data/SMS06000005000000001). [Regional chart](../../../figures/v2026.12/CH-03/06_regional_payrolls.svg).

The administrative QCEW is a useful triangulation of estimated payrolls, while lagging the monthly series:

| Geography | June 2026 covered jobs (k) | YoY jobs | Q2 weekly wage ($) | YoY weekly wage |
|---|---:|---:|---:|---:|
| United States | 157,300 (rounded) | +0.5% | 1,500 | +4.5% |
| Santa Clara County | 1,138.8 | +1.9% | 4,516 | +19.8% |
| King County, WA | 1,450.2 | +0.1% | 2,568 | +1.6% |
| Travis County, TX | 947.9 | +1.6% | 1,958 | +6.3% |

Source: [BLS December 2 QCEW release, Table 1](https://www.bls.gov/news.release/archives/cewqtr_12022026.htm). Covered jobs include UI-covered payrolls and have different coverage/timing from CES. QCEW national employment +0.5% confirms modest employment growth at midyear. Santa Clara's exceptionally high average weekly wage is composition-sensitive (including irregular compensation); it does not imply a median worker received a 19.8% raise. The county and metro boundaries differ. [County chart](../../../figures/v2026.12/CH-03/10_qcew_counties.svg).

## 8. Synthesis entering 2027

The defensible interpretation is **slow net nationwide job growth, concentration of incremental payrolls, lower gross hiring than the reopening era, materially weaker Information-sector demand, and modest real hourly wage pressure**. Lower national U-3/U-6 rates and fewer layoffs than a year earlier are important contrary evidence; a smaller measured labor force and longer unemployment duration qualify them. Professional/business services and manufacturing posted positive annual net job changes, and the latest available national technology occupational estimates remain above 2022.

[CH-01](../CH-01/README.md) found Q3 real GDP +2.3% YoY and nonfarm business output per hour +2.4%, but hours +0.2% and declining labor share. CH-03's November nonfarm payroll +0.48% YoY and sector findings are coherent with divergent output and employment growth, but quarterly output and monthly payroll are different measurement universes. No AI CapEx causal effect is estimated. The subsequent investment chapter should reconcile disclosed company CapEx, BEA fixed investment, labor input, imports and sector/value-added definitions; housing and fiscal chapters can then test whether labor-income, cost and payroll-tax changes transmit to their own outcomes. The same metrics can be refreshed in later runs without treating provisional data as final.

## Evidence pack and reproducibility

- [Panel](../../../data/processed/v2026.12/CH-03/panel.csv): 65 identified FRED series, Jan 2010–Nov 2026 (quarterly ECI through Q3; JOLTS through October), exact source display metadata in [fred_metadata.json](fred_metadata.json). The October 2025 CPS and CPI gaps remain explicit unavailable status rows. Supplemental OEWS, QCEW, recent graduate and announced-cut selected data are in [supplemental.py](supplemental.py). No raw third-party reports reproduced.
- [Rolling trajectory](../../../data/processed/v2026.12/CH-03/rolling_trajectory.csv) uses latest available matching calendar month/quarter or YTD window and 2010–26 columns, plus complete 3- and 12-month means for monthly series. Rate differences are percentage points, not percent changes. Sparse rows appear only where documented. No adjacent-value growth across gaps. QCEW YoY rates are publisher-reported, not back-calculated from rounded levels. Nominal index growth is not percentage-point change.
- [Derived monthly](../../../data/processed/v2026.12/CH-03/derived_monthly.csv): monthly payroll differences, openings/unemployed, CPI-adjusted earnings, private weekly wage-bill proxy, and complete-window Information flows. [Sector changes](../../../data/processed/v2026.12/CH-03/sector_changes.csv) retains residual needed to reconcile the total.
- [Local preflight](preflight.json), [series](series.csv), [sources](sources.csv), [claims](claims.csv), [transforms](transforms.csv), [validation](validation.txt), and [manifest](bundle_manifest.json) follow FND-02. Values in the chapter can be reconstructed from the frozen panel and supplemental inputs; displayed tables use rounded values. All source date/availability and unit/coverage fields are in the register. The BLS source tables are public domain; non-BLS sources are reference-only, and just selected reported facts are kept. NY Fed exact publication day was not established; conservatively dated to retrieval. FRED display updates are observable vintage evidence, not accession dates for historical data. Network downloads/ALFRED point-in-time files were not available: no raw publisher hash is claimed. Dated BLS archives serve as release checks.
- No complete nationwide state/metro coverage, longitudinal worker or visa microdata, occupation-by-seniority breakdown, WARN event deduplication, geography-adjusted wages, full historical QCEW or recent-graduate interactive series. Those are explicit data gaps, not zero. No 2026 full year or May 2026 OEWS estimate. Do not infer layoffs from net job changes or causality from co-movement.

From repository root (Python standard library):

```sh
python research/v2026.12/CH-03/build.py --out build/ch03-replay
python tools/vintage.py verify build/ch03-replay/snapshots/staged/v2026.12/CH-03
```

Build reconstructs the strict observation bundle and all ten self-contained SVGs. See [claims.csv](claims.csv) for pending-review claim lineage.
