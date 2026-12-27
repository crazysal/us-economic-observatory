"""Standalone SVG charts; all values come from frozen CH-10 or accepted parents."""
from tools.charting import Figure,COLORS

def draw_charts(out,by,v,dx,months,quarters):
    def series(s,label,c,ds,scale=1):
        return label,[(z/scale if (z:=v(s,p)) is not None else None) for p in ds],COLORS[c]
    def derived(s,label,c,ds):
        return label,[float(dx[s,p]["value"]) if (s,p) in dx else None for p in ds],COLORS[c]
    def b(s,p,lab,c,scale=1):return lab,v(s,p)/scale,COLORS[c]
    percent=lambda z:f"{z:.2f}%"
    tr=lambda z:f"${z:.2f}T"
    pp=lambda z:f"{z:+.2f} pp"
    nov="2026-11-01";prev="2025-11-01";q="2026-07-01";q2="2026-04-01"
    fig=Figure("The rate regime remains well above pre-pandemic levels",
        "U.S. monthly effective policy rate and Treasury constant-maturity yields · Jan 2019–Nov 2026",
        ["Source: Federal Reserve H.15 via FRED, Dec 1, 2026; FOMC Dec 9 decision: target 4.00–4.25%, effective Dec 10.",
         "Nominal yields and effective funds rate are monthly averages; the target is a decision, not an observed rate.",
         "Real TIPS yield is inflation-indexed market yield. Ex-post proxy subtracts trailing SA CPI-U inflation (accepted CH-04)."])
    fig.line(0,"Nominal interest rates",months,[series(s,l,c,months) for s,l,c in [("FEDFUNDS","Effective federal funds",1),("GS2","2-year Treasury",2),("GS10","10-year Treasury",0)]],"Percent, annual rate",zero=True,fmt=percent)
    fig.line(1,"Yield curve slope and real-rate measures",months,[derived("yield_10y_minus_2y","10Y minus 2Y (pp)",1,months),series("FII10","10Y TIPS real yield (%)",0,months),derived("policy_rate_less_trailing_cpi","Funds less trailing CPI (pp)",2,months)],"Percent / percentage points",zero=True,fmt=lambda z:f"{z:+.2f}")
    fig.save(out/"01_rate_regime.svg")
    ds=[r["period_start"] for r in sorted(by["h41_total_assets","US"],key=lambda r:r["period_start"])]
    fig=Figure("Fed assets turn upward from their 2025 December level",
        "Federal Reserve H.4.1 · selected mid-December Wednesdays 2019–26 · USD trillions, NSA",
        ["Source: Federal Reserve H.4.1 dated releases 2019–26; latest Dec 17 release (Dec 16 Wednesday).",
         "These are actual Wednesday stocks, not monthly averages or summed balances. Total reverse repos include foreign official accounts.",
         "Reserve balances and reverse repos are Fed liabilities; total assets not additive with these measures."])
    fig.line(0,"Selected December Federal Reserve total assets",ds,[series("h41_total_assets","Consolidated assets",1,ds,1e6)],"USD trillion",zero=True,freq="annual",fmt=tr)
    fig.line(1,"Selected December reserve balances and reverse repos",ds,[series("h41_reserves","Reserve balances",0,ds,1e6),series("h41_reverse_repo","Total reverse repos",2,ds,1e6)],"USD trillion",zero=True,freq="annual",fmt=tr)
    fig.save(out/"02_fed_liquidity.svg")
    fig=Figure("Bank lending and deposits both expanded in 2026",
        "U.S. commercial banks · H.8 seasonally adjusted monthly average balances, Jan 2019–Nov 2026",
        ["Source: Federal Reserve H.8 Dec 18 vintage, FRED LOANS, DPSACBM027SBOG, BUSLOANS, CREACBM027SBOG, CONSUMER.",
         "November 2026 H.8 benchmark incorporates September Call Report; stock changes are not gross originations.",
         "C&I, CRE and consumer categories selected; other loan categories not shown. Nominal values, not inflation adjusted."])
    fig.line(0,"All commercial banks: loans and deposits",months,[series("LOANS","Loans and leases",1,months,1000),series("DPSACBM027SBOG","Deposits",0,months,1000)],"Nominal USD trillion",zero=True,fmt=tr)
    fig.line(1,"Selected bank loan book components",months,[series(s,l,c,months,1000) for s,l,c in [("BUSLOANS","Commercial & industrial",1),("CREACBM027SBOG","Commercial real estate",2),("CONSUMER","Consumer loans",0)]],"Nominal USD trillion",zero=True,fmt=tr)
    fig.save(out/"03_bank_balances.svg")
    fig=Figure("Smaller domestic banks carry more concentrated CRE books",
        "U.S. H.8 top 25 domestically chartered banks vs all other domestic banks · November 2026, SA",
        ["Source: Federal Reserve H.8 tables 6 and 8, Dec 18, 2026; November monthly average balances.",
         "Large = 25 largest domestic banks by domestic assets; other = remaining domestic. Not a legal regional-bank category.",
         "Ratios use matched cohort denominators. Concentration is not asset quality, risk-weighted exposure or probability of default."])
    codes=[("cre_loan_ratio","CRE / loans"),("cre_assets_ratio","CRE / assets"),("loan_deposit_ratio","Loans / deposits"),("cash_assets_ratio","Cash / assets"),("ndfi_loan_ratio","NDFI loans / loans")]
    fig.bar(0,"Largest 25 domestic commercial banks",[(l,float(dx["large_"+s,nov]["value"]),COLORS[1]) for s,l in codes],"Percent",fmt=percent,lim=(0,101))
    fig.bar(1,"Other domestic commercial banks",[(l,float(dx["small_"+s,nov]["value"]),COLORS[0]) for s,l in codes],"Percent",fmt=percent,lim=(0,101))
    fig.save(out/"04_bank_concentration.svg")
    fig=Figure("Bank profits recovered; margins differ across asset sizes",
        "FDIC-insured institutions · quarter flows and annualized ratios · 2019 Q1–2026 Q3",
        ["Source: FDIC Q3 2026 Quarterly Banking Profile, Nov 24 statement charts 1 and 3.",
         "Net income is a quarterly flow. NIM is annualized net interest income relative to average earning assets.",
         "Asset-size categories can change; neither profit nor NIM is a risk-adjusted return."])
    fig.line(0,"Industry quarterly net income",quarters,[series("fdic_net_income","Net income",1,quarters)],"Nominal USD billion per quarter",zero=True,freq="quarterly",fmt=lambda z:f"${z:.1f}B")
    fig.line(1,"Net interest margin by bank asset-size group",quarters,[series("fdic_nim_"+s,l,c,quarters) for s,l,c in [("industry","Industry",4),("gt250b",">$250B",1),("100to250b","$100–250B",3),("10to100b","$10–100B",2),("1to10b","$1–10B",0),("lt1b","<$1B",5)]],"Percent, annualized",zero=True,freq="quarterly",fmt=percent)
    fig.save(out/"05_bank_profitability.svg")
    fig=Figure("Securities valuation losses and loan losses are distinct",
        "FDIC-insured institutions · unrealized securities loss stocks and loan performance · through Q3 2026",
        ["Source: FDIC Q3 2022–25 original QBP prints; Q3 2026 statement, charts 2, 7 and 9.",
         "Unrealized AFS/HTM loss magnitude is an end-quarter stock, not realized losses or capital depletion.",
         "Q3 2026 realized securities gains/losses changed −$8.48B versus Q2; not added to unrealized losses."])
    ps=["2022-07-01","2023-07-01","2024-07-01","2025-07-01",q2,q]
    fig.bar(0,"Unrealized securities losses: selected quarter ends",[(f"{p[:4]} Q{(int(p[5:7])-1)//3+1}",v("fdic_unrealized_losses",p),COLORS[2]) for p in ps],"Nominal USD billion, loss magnitude",fmt=lambda z:f"${z:.1f}B")
    fig.line(1,"Industry loan performance",quarters,[series("fdic_pdna","30+ past-due / nonaccrual",2,quarters),series("fdic_nco","Net charge-off (annualized)",1,quarters)],"Percent of loans (publisher ratios)",zero=True,freq="quarterly",fmt=percent)
    fig.save(out/"06_asset_quality.svg")
    fig=Figure("Capital ratios remain high; funding composition shifted",
        "Federal Reserve Nov 2026 Financial Stability Report · quarterly through 2026 Q2",
        ["Source: Federal Reserve Financial Stability Report Nov 13, 2026, accessibility figures 3.1 and 4.3.",
         "CET1 divided by risk-weighted assets (BHC/IHC sample); GSIBs, large non-GSIBs >$100B, other BHCs.",
         "Funding shares use total assets, not total deposits; wholesale and uninsured may overlap. Latest Q2, not Q3."])
    qs=quarters[:-1]
    fig.line(0,"Risk-based CET1 capital ratio by bank holding-company group",qs,[series(s,l,c,qs) for s,l,c in [("fsr_cet1_gsib","GSIBs",1),("fsr_cet1_large_non_gsib","Large non-GSIBs",2),("fsr_cet1_other","Other BHCs",0)]],"Percent of risk-weighted assets",zero=True,freq="quarterly",fmt=percent)
    fig.line(1,"Bank funding sources relative to total assets",qs,[series("fsr_uninsured_assets","Uninsured deposits",1,qs),series("fsr_wholesale_assets","Short-term wholesale",0,qs)],"Percent of total assets",zero=True,freq="quarterly",fmt=percent)
    fig.save(out/"07_capital_funding.svg")
    fig=Figure("Loan growth coexists with cautious surveyed lenders",
        "U.S. domestic-bank SLOOS · net share reporting a change over prior 3 months · 2019–2026 Q3",
        ["Source: Federal Reserve SLOOS via FRED; Oct 2026 survey Nov 2, 61 domestic respondents.",
         "Quarter labels describe preceding quarter's conditions, not FRED survey-date quarter; zero = net unchanged.",
         "Positive tightening = tighter minus easier; positive demand = stronger minus weaker. Not volume-weighted."])
    fig.line(0,"C&I loans: net standards tightening and stronger demand",quarters,[series(s,l,c,quarters) for s,l,c in [("DRTSCILM","Tightening large/mid firms",1),("DRTSCIS","Tightening small firms",2),("DRSDCILM","Demand large/mid firms",0),("DRSDCIS","Demand small firms",3)]],"Net percent of respondents",zero=True,freq="quarterly",fmt=lambda z:f"{z:+.1f}%")
    fig.line(1,"CRE lending conditions by loan category",quarters,[series(s,l,c,quarters) for s,l,c in [("SUBLPDRCSC","Tightening construction",2),("SUBLPDRCSN","Tightening nonfarm CRE",1),("SUBLPDRCSM","Tightening multifamily",3),("SUBLPDRCDN","Demand nonfarm CRE",0)]],"Net percent of respondents",zero=True,freq="quarterly",fmt=lambda z:f"{z:+.1f}%")
    fig.save(out/"08_lending_standards.svg")
    fig=Figure("CRE distress varies by bank size and loan segment",
        "FDIC non-owner-occupied nonfarm nonresidential CRE · quarterly 30+ days past due or nonaccrual",
        ["Source: FDIC Q3 2026 QBP statement chart 10; accepted CH-05 Fed commercial bank CRE delinquency series.",
         "FDIC asset-size segments and H.8 domestic-bank size cohorts are not interchangeable.",
         "FDIC selected CRE subset; Fed broad CRE (excluding farmland) measure differs. Not loss or default forecast."])
    fig.line(0,"FDIC selected CRE loan PDNA by asset-size bucket",quarters,[series("fdic_cre_pdna_"+s,l,c,quarters) for s,l,c in [("gt250b",">$250B",1),("100to250b","$100–250B",2),("10to100b","$10–100B",0),("1to10b","$1–10B",3),("lt1b","<$1B",5)]],"Percent of each group's selected CRE loans",zero=True,freq="quarterly",fmt=percent)
    fig.line(1,"Fed broad commercial-bank CRE delinquency (accepted CH-05)",quarters,[series("DRCRELEXFACBS","Broad CRE delinquency",1,quarters)],"Percent, SA",zero=True,freq="quarterly",fmt=percent)
    fig.save(out/"09_cre_quality.svg")
    octs=[f"{y}-10-01" for y in range(2019,2027)]
    terms=quarters
    fig=Figure("Consumer borrowing costs stay elevated",
        "Federal Reserve G.19 · nonmortgage credit outstanding and commercial bank loan terms, 2019–26",
        ["Source: G.19 Dec 7, 2026 (October preliminary); FRED term series last available August 2026.",
         "Matched October balances are SA across lenders; credit excludes real-estate-secured loans. Stocks, not gross borrowing.",
         "Terms are selected survey months (Feb/May/Aug/Nov), not monthly averages of all lenders or borrower-specific quotes."])
    fig.line(0,"Nonmortgage credit outstanding: matched October levels",octs,[series(s,l,c,octs,1e6) for s,l,c in [("TOTALSL","Total",1),("NONREVSL","Nonrevolving",0),("REVOLSL","Revolving",2)]],"Nominal USD trillion",zero=True,freq="annual",fmt=tr)
    fig.line(1,"Bank credit terms: February, May, August and November surveys",terms,[(l,[v(s,f"{p[:4]}-{int(p[5:7])+1:02d}-01") for p in terms],COLORS[c]) for s,l,c in [("TERMCBCCALLNS","Credit cards (all)",1),("TERMCBCCINTNS","Cards assessed interest",2),("TERMCBAUTO48NS","48-month new auto loan",0)]],"Percent, NSA; survey month within quarter",zero=True,freq="quarterly",fmt=percent)
    fig.save(out/"10_consumer_credit.svg")
    fig=Figure("Consumer repayment stress is not one measure",
        "U.S. household debt service burden and loan delinquency · accepted CH-04 quarterly history",
        ["Source: accepted CH-04, Fed household debt service and bank delinquency rates; NY Fed CCP Q3 2026.",
         "Debt service denominator = disposable personal income; bank delinquency is 30+ days past due/nonaccrual balance share.",
         "NY Fed 90+ transition is annualized flow into serious delinquency, not stock delinquency or charge-off.",
         "Student-loan repayment and credit reporting disrupted in 2020–24; resumed in 2025. Interpret the break accordingly."],panels=3)
    fig.line(0,"Required household debt payments relative to income",quarters,[series("TDSP","Total debt service",1,quarters),series("CDSP","Consumer debt service",0,quarters)],"Percent of disposable personal income, SA",zero=True,freq="quarterly",fmt=percent)
    fig.line(1,"Bank loan delinquency: outstanding balances 30+ days past due or nonaccrual",quarters,[series(s,l,c,quarters) for s,l,c in [("DRCCLACBS","Bank cards",1),("DRCLACBS","Bank consumer",0),("DRSFRMACBS","Bank residential mortgage",3)]],"Percent of loans, SA",zero=True,freq="quarterly",fmt=percent)
    q3s=[p for p in quarters if p[5:7]=="07"]
    fig.line(2,"NY Fed CCP: annualized flow into serious delinquency, matched Q3",q3s,[series(s,l,c,q3s) for s,l,c in [("ny_card_serious_flow","Credit cards",2),("ny_auto_serious_flow","Auto loans",0),("ny_student_serious_flow","Student loans",3)]],"Percent of eligible balance, annualized",zero=True,freq="annual",fmt=percent)
    fig.save(out/"11_household_stress.svg")
