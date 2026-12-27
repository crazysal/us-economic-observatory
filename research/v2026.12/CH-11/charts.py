"""Self-contained chapter figures from dated evidence and matched-period calculations."""
from tools.charting import Figure, COLORS

def draw_charts(out,v,dx,fiscal,ytd,quarters):
    pc=lambda z:f"{z:.1f}%"
    tr=lambda z:f"${z:.2f}T"
    bn=lambda z:f"${z:.1f}B"
    def series(s,l,c,ps,scale=1):
        return l,[x/scale if (x:=v(s,p)) is not None else None for p in ps],COLORS[c]
    def derive(s,l,c,ps,scale=1):
        return l,[float(dx[s,p]["value"])/scale if (s,p) in dx else None for p in ps],COLORS[c]
    def bar(s,p,l,c,scale=1):
        return l,v(s,p)/scale,COLORS[c]
    def dbar(s,p,l,c,scale=1):
        return l,float(dx[s,p]["value"])/scale,COLORS[c]
    dates=[f"{int(p[:4])+1}-09-30" for p in fiscal]
    ytd_dates=[f"{int(p[:4])+1}-09-30" for p in ytd]
    f26=fiscal[-1]
    f=Figure("Federal receipts grew, but outlays grew faster in FY2026",
             "United States unified federal budget · FY2019–26 (Oct–Sep)",
             ["Source: Treasury Monthly Treasury Statement (MTS) Table 9 original September prints; FY2023 from Sept 2024 prior column.",
              "Nominal flows; deficit = net outlays − receipts. FY26 original deficit $1.992T; Nov 2026 revision $1.988T.",
              "GDP denominator = mean of four corresponding CH-01 nominal GDP SAAR quarters; ratios are not CBO's GDP vintage."])
    f.line(0,"Receipts, outlays and deficit",dates,[series("mts_fy_receipts","Receipts",0,fiscal,1e6),series("mts_fy_outlays","Net outlays",1,fiscal,1e6),derive("fy_deficit","Deficit",2,fiscal,1e6)],"Nominal USD trillion per FY",zero=True,fmt=tr,freq="annual")
    f.line(1,"Fiscal flows relative to fiscal-year GDP",dates,[derive(s,l,c,fiscal) for s,l,c in [("fy_receipts_gdp","Receipts / GDP",0),("fy_outlays_gdp","Outlays / GDP",1),("fy_deficit_gdp","Deficit / GDP",2)]],"Percent of FY nominal GDP",zero=True,fmt=pc,freq="annual")
    f.save(out/"01_federal_budget.svg")
    f=Figure("Income taxes and social-insurance receipts dominate revenue",
             "United States federal receipts and selected spending functions · FY2019–26",
             ["Source: Treasury MTS Table 9; customs receipts reused unchanged from accepted CH-09; FY2023 prior column of Sept 2024.",
              "Selected tax and spending categories, not exhaustive totals. Health function is distinct from Medicare.",
              "Net interest includes budget-accounting accrual adjustments. Credit re-estimates and timing can change other functional outlays."])
    f.line(0,"Selected sources of federal receipts",dates,[series(s,l,c,fiscal,1e6) for s,l,c in [("mts_fy_individual_tax","Individual income tax",1),("mts_fy_employment_retirement","Employment / retirement",0),("mts_fy_corporate_tax","Corporate income tax",2),("customs_cash_fy","Customs duties",3)]],"Nominal USD trillion per FY",zero=True,fmt=tr,freq="annual")
    f.line(1,"Selected federal outlay functions",dates,[series("mts_fy_"+s,l,c,fiscal,1e6) for s,l,c in [("social_security","Social Security",1),("medicare","Medicare",0),("health","Health",5),("interest","Net interest",2),("defense","National defense",3),("income_security","Income security",4)]],"Nominal USD trillion per FY",zero=True,fmt=tr,freq="annual")
    f.save(out/"02_budget_composition.svg")
    f=Figure("Net interest absorbs a growing share of federal receipts",
             "United States unified federal budget · FY2019–26",
             ["Source: Treasury MTS Table 9 original September prints (FY2023 prior column Sept 2024).",
              "Primary deficit = outlays − receipts − net interest. Positive is deficit; net interest is not gross Treasury interest expense.",
              "Share of receipts and share of outlays use separate denominators; neither is a household-style debt-service ratio."])
    f.line(0,"Total deficit, primary deficit and net interest",dates,[derive("fy_deficit","Total deficit",2,fiscal,1e6),derive("fy_primary_deficit","Primary deficit",1,fiscal,1e6),series("mts_fy_interest","Net interest",0,fiscal,1e6)],"Nominal USD trillion per FY",zero=True,fmt=tr,freq="annual")
    f.line(1,"Net interest burden",dates,[derive("fy_interest_receipts","Interest / receipts",2,fiscal),derive("fy_interest_outlays","Interest / outlays",1,fiscal),derive("fy_interest_gdp","Interest / GDP",0,fiscal)],"Percent",zero=True,fmt=pc,freq="annual")
    f.save(out/"03_interest_burden.svg")
    f=Figure("Treasury debt outstanding is above $40 trillion",
             "United States Treasury securities · FY-end stocks 2019–26; Nov 30, 2026 update",
             ["Source: MTS Table 6 September reports; FY2023 from prior-year start in Sept 2024; Nov 2026 MSPD Table I.",
              "Nov 30, 2026 MSPD: gross $40.906T; public-held $33.083T; intragovernmental $7.823T. Excludes agency debt.",
              "Gross includes intragovernmental holdings; debt growth is not identical to the budget deficit. FY GDP from accepted CH-01."])
    f.line(0,"Debt securities outstanding: September 30",dates,[series("mts_debt_"+s,l,c,dates,1e6) for s,l,c in [("gross","Gross Treasury debt",1),("public","Held by the public",0),("intragovernmental","Intragovernmental",2)]],"Nominal USD trillion, end-FY",zero=True,fmt=tr,freq="annual")
    f.line(1,"Debt stocks relative to matched FY GDP",dates,[derive("fy_debt_gross_gdp","Gross / FY GDP",1,fiscal),derive("fy_debt_public_gdp","Public / FY GDP",0,fiscal)],"Percent of nominal FY GDP",zero=True,fmt=pc,freq="annual")
    f.save(out/"04_debt_stock.svg")
    f=Figure("FY2027 started with a wider two-month deficit",
             "United States federal budget · matched Oct–Nov windows, FY2023–27; USD billions",
             ["Source: Treasury November MTS reports (FY2026 and FY2027 from Dec 10, 2026 release). Customs: accepted CH-09.",
              "Each point is only Oct–Nov, labeled by fiscal year ending the following September. No annualization.",
              "Payment calendar effects and reporting adjustments matter; International Affairs includes foreign military sales timing."])
    f.line(0,"First two fiscal months: aggregate flows",ytd_dates,[series("mts_octnov_receipts","Receipts",0,ytd,1000),series("mts_octnov_outlays","Net outlays",1,ytd,1000),derive("octnov_deficit","Deficit",2,ytd,1000)],"Nominal USD billion, 2-month total",zero=True,fmt=bn,freq="annual")
    f.line(1,"Selected first-two-month outlay functions",ytd_dates,[series("mts_octnov_"+s,l,c,ytd,1000) for s,l,c in [("social_security","Social Security",1),("defense","National defense",2),("interest","Net interest",0),("medicare","Medicare",3),("intl_affairs","International Affairs",4)]],"Nominal USD billion, 2-month total",zero=True,fmt=bn,freq="annual")
    f.save(out/"05_fy27_opening.svg")
    f=Figure("More Treasury bills outstanding increase short-term rollover exposure",
             "United States public-held marketable Treasury stocks · matched November 2024–26",
             ["Source: MSPD Table I Nov 2024–26; Nov 2026 Treasury average-rate table; Nov 4 Treasury TBAC refunding.",
              "Bills are 23.4% of public-held marketable debt in Nov 2026; this is not the share of all debt maturing within a year.",
              "Weighted average maturity 69.1 months on Nov 2. Average contractual rates differ from new-issue market yields."])
    ps=["2024-11-30","2025-11-30","2026-11-30"]
    f.line(0,"Public-held marketable securities by instrument",ps,[series("mspd_public_"+s,l,c,ps,1e6) for s,l,c in [("notes","Notes",1),("bills","Bills",2),("bonds","Bonds",0),("tips","TIPS",3),("frn","Floating-rate notes",4)]],"Nominal USD trillion, end-Nov",zero=True,fmt=tr,freq="annual")
    p="2026-11-01"
    f.bar(1,"Average interest rate on outstanding securities, November 2026",[bar("treasury_avg_rate_"+s,p,l,c) for s,l,c in [("marketable","Total marketable",1),("bills","Bills",2),("notes","Notes",0),("bonds","Bonds",0),("tips","TIPS (coupon)",3),("frn","Floating-rate notes",4)]],"Percent, Treasury published rates",fmt=lambda z:f"{z:.3f}%")
    f.save(out/"06_debt_funding.svg")
    f=Figure("State and local expenditure outran current receipts",
             "United States combined state/local national accounts · Q1 2019–Q3 2026 · SAAR",
             ["Source: BEA NIPA Table 3.3 via FRED (Dec 23 vintage; historical grants FGSL Oct 29, latest matches December table).",
              "Current expenditure and tax receipts are annualized flows, not quarterly cash amounts. Current receipts = expenditure + net saving (NIPA identity).",
              "Federal grants also appear in federal accounts; do not sum without consolidation. Not legal state or municipal budget balances."])
    f.line(0,"Current receipts, current expenditure, taxes and federal grants",quarters,[series(s,l,c,quarters,1000) for s,l,c in [("sl_current_exp","Current expenditures",1),("sl_tax","Current taxes",0),("sl_federal_grants","Federal grants",2)]]+[derive("sl_current_receipts_derived","Current receipts",3,quarters,1000)],"Nominal USD trillion, SAAR",zero=True,fmt=tr,freq="quarterly")
    f.line(1,"Net state/local government saving",quarters,[series("sl_net_saving","Net saving",2,quarters)],"Nominal USD billion, SAAR",zero=True,fmt=lambda z:f"${z:+.1f}B",freq="quarterly")
    f.save(out/"07_state_local.svg")
    f=Figure("Foreign assistance is a small, separate fiscal measure",
             "ForeignAssistance.gov reported disbursements and Treasury budget function · FY2019–25/26",
             ["Source: Pew Research Center July 21 2026, ForeignAssistance.gov July 1 data; Treasury MTS Table 9.",
              "Panel A is inflation-adjusted 2025 USD; panel B is nominal USD, different accounting scopes. Do not add or subtract categories.",
              "FY2026 disbursements incomplete, omitted. FY2025 nominal disbursements were 0.68% of federal net outlays."])
    f.line(0,"Reported aid disbursements (real, complete fiscal years)",dates[:-1],[series("aid_disbursement_real","Aid disbursements",0,fiscal[:-1],1e9)],"2025 USD billion per FY",zero=True,fmt=bn,freq="annual")
    f.line(1,"International Affairs function and nominal aid (separate scopes)",dates,[series("mts_fy_intl_affairs","International Affairs",1,fiscal,1000),series("aid_disbursement_nominal","Aid disbursements",0,fiscal,1e9)],"Nominal USD billion per FY",zero=True,fmt=bn,freq="annual")
    f.save(out/"08_foreign_assistance.svg")
    f=Figure("CBO baseline projects rising debt and net interest",
             "CONDITIONAL PROJECTION · February 2026 CBO current-law baseline · fiscal years 2026–36",
             ["Source: CBO Budget and Economic Outlook: 2026 to 2036, Feb 11 2026, Table 1-1; all years are projections.",
              "FY2026 here is the February projection, not the observed FY2026 budget. Assumes laws through Jan 14, 2026.",
              "Deficit is positive magnitude; primary + interest may not sum precisely to total due to rounding. Payment timing not smoothed."])
    ps=[f"{y-1}-10-01" for y in range(2026,2037)]
    ds=[f"{y}-09-30" for y in range(2026,2037)]
    f.line(0,"Projected debt held by public / GDP",ds,[series("cbo_baseline_debt_gdp","Public-held debt",1,ps)],"Percent of GDP",zero=True,fmt=pc,freq="annual")
    f.line(1,"Projected deficit and interest burdens",ds,[series("cbo_baseline_"+s,l,c,ps) for s,l,c in [("deficit_gdp","Total deficit",2),("primary_deficit_gdp","Primary deficit",1),("net_interest_gdp","Net interest",0)]],"Percent of GDP",zero=True,fmt=pc,freq="annual")
    f.save(out/"09_cbo_baseline.svg")
