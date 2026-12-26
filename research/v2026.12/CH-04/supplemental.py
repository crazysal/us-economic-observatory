"""Selected published statistical facts, not copies of lender or survey datasets."""
from datetime import date
NYFED = "Federal Reserve Bank of New York"
BOG = "Board of Governors of the Federal Reserve System (US)"
CENSUS = "U.S. Census Bureau"
SCF = "https://www.federalreserve.gov/publications/october-2026-changes-in-us-family-finances-from-2022-to-2025.htm"
SHED = "https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-accessible-version.htm"
POVERTY = "https://www.census.gov/library/publications/2026/demo/p60-290.html"
# Press release tables at the time of each Q3 release. USD trillions, then
# annualized percent of previously nonseriously-delinquent balances newly 90+ days late.
NY = {
    2019: ("2019-11-13", [9.44,.40,1.50,1.32,.88,.43,13.95], [.99,.83,9.26,2.34,5.16,4.67,2.27], 4.8),
    2020: ("2020-11-17", [9.86,.36,1.55,1.36,.81,.42,14.35], [.96,.69,4.36,2.09,4.73,4.14,1.70], 3.4),
    2021: ("2021-11-09", [10.67,.32,1.58,1.44,.80,.42,15.24], [.3,.3,1.1,1.6,3.2,2.8,.7], 2.7),
    2022: ("2022-11-15", [11.67,.32,1.57,1.52,.93,.49,16.51], [.50,.51,1.04,2.02,3.69,3.55,.94], 2.7),
    2023: ("2023-11-07", [12.14,.349,1.599,1.595,1.079,.529,17.291], [.72,.41,.77,2.53,5.78,4.96,1.28], 3.0),
    2024: ("2024-11-13", [12.594,.387,1.606,1.644,1.166,.546,17.943], [1.08,.43,.77,2.90,7.10,5.50,1.68], 3.5),
    2025: ("2025-11-05", [13.07,.422,1.653,1.655,1.233,.550,18.585], [1.28,1.27,14.26,2.99,7.05,5.35,3.03], 4.5),
    2026: ("2026-11-10", [13.374,.481,1.656,1.734,1.285,.575,19.105], [1.60,1.17,7.72,3.02,6.87,5.13,2.64], 5.0),
}
TYPES = ["mortgage", "heloc", "student", "auto", "card", "other", "total"]
def records():
    def row(sid,concept,code,year,val,day,url,publisher,unit,scale,kind,note,frequency="annual",price="not applicable"):
        start=f"{year}-07-01" if frequency=="quarterly" else f"{year}-01-01"
        end=f"{year}-09-30" if frequency=="quarterly" else f"{year}-12-31"
        return dict(sid=sid,concept=concept,code=code,period=start,end=end,value=str(val),date=day,url=url,
                    publisher=publisher,unit=unit,scale=scale,kind=kind,note=note,frequency=frequency,
                    price=price,geography="US",status="observed")
    for y,(day,balances,flows,stock) in NY.items():
        url=f"https://www.newyorkfed.org/newsevents/news/research/{y}/{day.replace('-','')}"
        for k,b,f in zip(TYPES,balances,flows):
            yield row(f"ny_{k}_balance",f"Consumer Credit Panel {k} debt balance",f"Q3 debt table: {k}",y,b,day,url,NYFED,
                      "USD trillion",10**12,"stock","End-September credit-report debt; selected press-release facts as published; rounding varies. 2026 mortgage reporting gap/re-reporting affects quarter change.", "quarterly","nominal")
            yield row(f"ny_{k}_serious_flow",f"Consumer Credit Panel {k} flow into serious delinquency",f"Q3 serious delinquency table: {k}",y,f,day,url,NYFED,
                      "percent",1,"flow_rate","Annualized transition of previously <90-days-late balances to 90+ days late; not a stock delinquency rate. Student repayment/reporting disruptions 2020–24; resumption in 2025.","quarterly")
        # 2019 and 2022 prevalence in the full report rather than the release text.
        stock_url={2019:"https://www.newyorkfed.org/medialibrary/interactives/householdcredit/data/pdf/hhdc_2019q3.pdf",
                   2022:"https://www.newyorkfed.org/medialibrary/interactives/householdcredit/data/pdf/hhdc_2022q3.pdf"}.get(y,url)
        yield row("ny_delinquent_stock","Consumer Credit Panel share of debt in any delinquency","Q3 summary: aggregate delinquency",y,stock,day,stock_url,NYFED,
                  "percent",1,"rate","Share of outstanding credit-report balances delinquent at quarter end; not annualized transition or fraction of borrowers.","quarterly")
    # Fed SCF, single 2025 survey report vintage for comparability. Survey years, not income reference years.
    for sid,concept,selector,vs in [
        ("scf_networth_median","SCF median family net worth","Table 2: all families median",{2022:211.1,2025:215.9}),
        ("scf_networth_mean","SCF mean family net worth","Table 2: all families mean",{2022:1164.1,2025:1241.5}),
        ("scf_owner_median","SCF median net worth, homeowners","Table 2: owner median",{2022:433.6,2025:458.9}),
        ("scf_renter_median","SCF median net worth, renter or other","Table 2: renter or other median",{2022:11.4,2025:10.6}),
    ]:
        for y,v in vs.items():
            yield row(sid,concept,selector,y,v,"2026-10-09",SCF,BOG,"2025 USD thousand",1000,"stock",
                      "Triennial SCF family survey; 2025-dollar estimates as restated in 2025 report; not Census household or Z.1 aggregate.",
                      price="constant 2025 USD")
    for y,v in zip((2013,2016,2019,2022,2025),(8.2,7.0,7.4,6.5,8.6)):
        yield row("scf_high_dsr","SCF families with debt payments exceeding 40% of income","Table 5: fraction with payment to income >40%",y,v,"2026-10-09",SCF,BOG,"percent",1,"rate","Triennial family survey; fraction of families, not aggregate debt service ratio.")
    for sid,concept,selector,start,vs,note in [
        ("shed_okay","Adults doing okay or comfortable financially","Figure 1",2019,[75,75,78,73,72,73,73],"Self-reported financial well-being, all adults."),
        ("shed_cash400","Adults who would use cash or equivalent for $400 emergency","Figure 24",2013,[50,53,54,56,59,61,63,64,68,63,63,63,63],"Cash or equivalent includes card paid in full at next statement; hypothetical would, not could."),
        ("shed_retirement","Nonretired adults who view retirement savings as on track","Figure 26",2019,[37,36,40,31,34,35,35],"Self-reported status among nonretirees, not objective adequacy."),
        ("shed_skip_medical","Adults skipping medical treatment because of cost","Figure 22",2013,[32,31,27,25,27,24,25,23,24,28,27,28,26],"All adults; treatment skipped because of cost in previous year."),
    ]:
        for y,v in enumerate(vs,start):
            yield row(sid,concept,selector,y,v,"2026-05-13",SHED,BOG,"percent",1,"rate",note+" SHED 2025 report vintage; October 2025 survey.")
    for y,v in [(2024,10.7),(2025,10.2)]:
        yield row("poverty_official","Census official poverty rate","Figure 2, Table 1",y,v,"2026-09-15",POVERTY,CENSUS,"percent",1,"rate","CPS ASEC persons, money income before taxes; 2025 report vintage.")
    yield row("poverty_spm","Census Supplemental Poverty Measure rate","Figure 3, Table 4",2025,13.1,"2026-09-15",POVERTY,CENSUS,"percent",1,"rate","SPM accounts for selected noncash benefits, taxes, necessary expenses and geographically adjusted thresholds. 2025 estimate not statistically different from 2024.")
    # CE mean expenditures by consumer unit, latest overlapping published table
    # for each year; 2024 total revised in 2025 release.
    for y,vals in {
        2019:[82852,63036,8169,20679,10742,5193,3529,4432],
        2020:[84352,61332,7310,21417,9826,5177,3667,4408],
        2021:[87432,66928,8289,22624,10961,5452,3704,4684],
        2022:[94003,72973,9343,24298,12295,5856,3848,4990],
        2023:[101805,77158,9985,25436,13174,6159,4049,5370],
        2024:[104207,78527,10169,26266,13318,6197,4055,5660],
        2025:[110847,81905,10633,27790,13492,6470,4310,6272],
    }.items():
        day,table=("2022-09-08","Table A") if y<=2021 else ("2025-12-19","Table A") if y<=2023 else ("2026-10-29","Table 1")
        url=f"https://www.bls.gov/news.release/archives/cesan_{day[5:7]}{day[8:]}{day[:4]}.htm"
        for (code,label),v in zip([("income","Average pretax income"),("spending","Average total expenditure"),
                                  ("food","Food"),("housing","Housing"),("transport","Transportation"),
                                  ("health","Healthcare"),("health_ins","Health insurance"),("rented","Rented dwellings")], vals):
            yield row("ce_"+code,"CE all consumer units: "+label,table+": "+label,y,v,day,url,"U.S. Bureau of Labor Statistics",
                      "USD/consumer unit/year",1,"flow","BLS CE annual means, nominal. Rented dwellings averaged over all units, not rent paid by renter only. Mixed recent table vintages; 2025 geographic sample changed, Oct/Nov not collected, weights adjusted.",
                      price="nominal")
    url="https://www.bls.gov/news.release/archives/cesan_10292026.htm"
    for y,v in ((2024,4736),(2025,4931)):
        yield row("ce_utilities","CE mean utilities, fuels and public services","Table 1: Utilities, fuels and public services",y,v,"2026-10-29",url,"U.S. Bureau of Labor Statistics","USD/consumer unit/year",1,"flow","Subset of housing; average all units; expenditures not unit prices or consumption. 2025 weighted for missing Oct/Nov.",price="nominal")
    for n,(income,spending) in enumerate(zip([18125,46080,78584,126349,286188],[37935,51405,68983,92250,159512]),1):
        for code,label,v in [("income","Mean pretax income",income),("spending","Mean total spending",spending)]:
            yield row(f"ce_q{n}_{code}",f"CE income quintile {n}: {label}",f"Table 3: quintile {n} {label}",2025,v,"2026-10-29",url,
                      "U.S. Bureau of Labor Statistics","USD/consumer unit/year",1,"flow","Sorted by prior-tax income within quarter; age/composition, asset drawdowns, financing and measurement differ across groups. A difference of means is not personal saving.",price="nominal")
