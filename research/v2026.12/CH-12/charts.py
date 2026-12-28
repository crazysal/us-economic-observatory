"""CH-12 standalone figures. All inputs from frozen chapter observations."""
from tools.charting import Figure, COLORS, tx, ln

def draw_charts(out,v,dx,quarters,months):
    pc=lambda z:f"{z:.1f}%"
    pp=lambda z:f"{z:+.2f} pp"
    tr=lambda z:f"USD {z:.2f}T"
    bn=lambda z:f"USD {z:.1f}B"
    def s(code,label,c,ps,scale=1,g="US"):
        return label,[x/scale if (x:=v(code,p,g)) is not None else None for p in ps],COLORS[c]
    def d(code,label,c,ps,scale=1,g="US"):
        return label,[float(dx[code,g,p]["value"])/scale if (code,g,p) in dx else None for p in ps],COLORS[c]
    def ticks(f,panel,dates,indices,labels):
        bottom=321+panel*290
        for j,label in zip(indices,labels):
            x=75+625*j/max(1,len(dates)-1)
            f.s.extend([ln(x,bottom,x,bottom+5),tx(x,bottom+19,label,11,anchor="middle")])
    def bar(code,p,label,c,g="US"):
        return label,v(code,p,g),COLORS[c]
    f=Figure("US corporate equity values more than doubled since 2019",
             "Federal Reserve Financial Accounts · quarterly end-period values, Q1 2019–Q3 2026",
             ["Source: Federal Reserve Z.1 BOGZ1LM883164105Q (Dec 10); accepted CH-01 BEA nominal GDP (Dec 23).",
              "All domestic sectors corporate equity liabilities, estimated nominal market values; not an S&P 500 return or listed-market-only value.",
              "Stock divided by quarterly GDP at seasonally adjusted annual rate; scaling, not a flow share. Valuations and issuance both affect stock."])
    f.line(0,"Corporate equity liabilities",quarters,[s("BOGZ1LM883164105Q","Equities outstanding",1,quarters,1e6)],"Nominal USD trillion, EOP",zero=True,fmt=tr,freq="quarterly")
    f.line(1,"Equity liabilities relative to annualized GDP",quarters,[d("equity_liabilities_gdp","Equities / GDP",0,quarters)],"Percent of annualized current-dollar GDP",zero=True,fmt=pc,freq="quarterly")
    f.save(out/"01_equity_scale.svg")
    fy=[f"{y-1}-10-01" for y in range(2019,2027)];ds=[f"{y}-09-30" for y in range(2019,2027)]
    f=Figure("Equal-weight fund outperformed cap-weight fund in 2026",
             "Issuer-reported fund performance · September fiscal years 2019–26; Jan–Nov 2026 YTD",
             ["Source: SPY 2022 and 2026 SEC N-30D Financial Highlights; State Street and Invesco Nov 30 issuer performance displays.",
              "Panel A: NAV appreciation excludes distributions; total returns reinvest distributions, net of fund expenses. NAV is not exchange price.",
              "Panel B: equal-weight relative return is a breadth proxy (not fraction of stocks rising); 6.75 pp difference. Not licensed index data."])
    f.line(0,"SPY fiscal-year return versus undistributed NAV change",ds,[s("spy_fy_total_return","Total return",1,fy),d("spy_nav_change","NAV change",0,fy)],"Percent; FY ending September 30",zero=True,fmt=pc,freq="annual")
    p="2026-01-01"
    f.bar(1,"Same-window YTD total returns through November 30, 2026",[bar("spy_ytd",p,"SPY · cap-weight proxy",1),bar("rsp_ytd",p,"RSP · equal-weight proxy",0)],"Percent, NAV total return",fmt=pc)
    f.save(out/"02_market_returns.svg")
    p="2026-09-30"
    f=Figure("Large-cap ownership remains concentrated in selected industries",
             "SPY fund net asset weights · September 30, 2026, issuer statutory report",
             ["Source: State Street SPDR S&P 500 ETF Trust Form N-30D Financial Highlights / industry breakdown (SEC EDGAR).",
              "Four selected non-overlapping industries together comprise 44.8% of fund net assets. Not the market-wide top-ten weight.",
              "Not a recommendation; the fund is a cap-weight proxy, and industry categories are narrower than broad sectors."],panels=1)
    f.bar(0,"Selected industry groups", [bar("spy_"+a+"_weight",p,l,c) for a,l,c in [("semi","Semiconductors & equipment",1),("software","Software",0),("hardware","Technology hardware",2),("interactive","Interactive media & services",3)]],"Percent of SPY fund net assets",fmt=pc)
    f.save(out/"03_equity_concentration.svg")
    f=Figure("Treasury curve steepened; credit risk appetite remained strong",
             "US interest rates and corporate credit indicators · Jan 2019–Nov 2026 (latest varies)",
             ["Source: Accepted CH-10 H.15 monthly means; Fed Financial Stability Report Nov 13, 2026 Fig. 1.9 (staff model).",
              "EBP shown at selected quarter-ending months, 2019 Q3–2026 Q3; zero historical mean, negative implies above-average risk appetite.",
              "Fed Oct 28 narrative: high-yield OAS ~3 pp, BBB ~1 pp; exact ICE series not redistributed. EBP is not option-adjusted spread."])
    f.line(0,"Treasury nominal and inflation-indexed yields",months,[s("GS10","10-year nominal",1,months),s("GS2","2-year nominal",0,months),s("FII10","10-year real",2,months)],"Percent, monthly average yield",zero=True,fmt=pc)
    qm=[p for p in months if p[5:7] in ("03","06","09","12")]
    f.line(1,"Curve slope and modeled corporate risk premium",qm,[d("treasury_10y_2y","10y – 2y",1,qm),s("ebp","Excess bond premium",2,qm)],"Percentage points, quarter-ending months",zero=True,fmt=pp,freq="monthly")
    ticks(f,1,qm,[j for j,p in enumerate(qm) if p[5:7]=="12"],[p[:4] for p in qm if p[5:7]=="12"])
    f.save(out/"04_rates_credit.svg")
    f=Figure("The broad dollar strengthened again in late 2026",
             "Federal Reserve broad dollar indices and EIA WTI crude · monthly, Jan 2019–Nov 2026",
             ["Source: Federal Reserve G.5 TWEXBGSMTH and RTWEXBGS Dec 1; WTI accepted CH-08 EIA MCOILWTICO.",
              "Both broad dollar indices have Jan 2006=100. Real index adjusts for relative prices; increase = appreciation.",
              "WTI is nominal spot price monthly mean, not futures investment return; no causal inference from co-movement."])
    f.line(0,"Broad trade-weighted US dollar",months,[s("TWEXBGSMTH","Nominal",1,months),s("RTWEXBGS","Real",0,months)],"Index Jan 2006 = 100",fmt=lambda x:f"{x:.2f}")
    f.line(1,"US WTI crude oil spot price",months,[s("MCOILWTICO","WTI",2,months)],"Nominal USD per barrel",zero=True,fmt=lambda x:f"USD {x:.2f}")
    f.save(out/"05_dollar_oil.svg")
    ps=["2023-01-01","2024-01-01","2025-01-01"];ms=["2026-09-01","2026-10-01","2026-11-01"]
    f=Figure("Metals and energy eased from elevated levels in November",
             "World Bank Pink Sheet · annual averages 2023–25; Sep–Nov 2026 monthly averages",
             ["Source: World Bank Commodity Price Data (Pink Sheet), Dec 2, 2026. Nominal global commodity group indices (2010=100).",
              "Annual and monthly averages are displayed in separate panels, not spliced. Gold and copper individual prices in frozen inputs.",
              "November averages: gold USD 3,821/troy oz, copper USD 13,109/metric ton. No commodity investment return implied."])
    for i,(freq,ps0) in enumerate([("annual",ps),("monthly",ms)]):
        f.line(i,"Annual averages" if i==0 else "Monthly averages, September–November 2026",ps0,[s("wb_"+k+"_"+freq,l,c,ps0,g="WORLD") for k,l,c in [("energy","Energy",2),("metals","Metals & minerals",1),("food","Food",0)]],"Index 2010=100",zero=True,fmt=lambda z:f"{z:.1f}",freq=freq)
    ticks(f,1,ms,[0,1,2],["Sep 2026","Oct 2026","Nov 2026"])
    f.save(out/"06_commodity_benchmarks.svg")
    f=Figure("The current-account deficit widened sharply in Q3 2026",
             "BEA international transactions · quarterly seasonally adjusted flows, Q1 2019–Q3 2026",
             ["Source: BEA ITA Table 1.2 via FRED, Dec 18 vintage; GDP denominator accepted CH-01 (Dec 23). Q3 preliminary.",
              "Goods + services + primary income + secondary income = current account, subject to rounding; ITA differs from CH-09 monthly trade.",
              "Quarterly deficit divided by quarterly GDP (SAAR / 4); trailing four-quarter ratio uses sum of four flows and matched GDP."])
    f.line(0,"Current account and its four components",quarters,[s(k,l,c,quarters,1000) for k,l,c in [("IEABC","Current account",2),("IEABCG","Goods",1),("IEABCS","Services",0),("IEABCPI","Primary income",3),("IEABCSI","Secondary income",4)]],"Nominal USD billion per quarter, SA",zero=True,fmt=bn,freq="quarterly")
    # rolling series keyed by window start; align visually with end quarter.
    a=d("ca_4q_gdp","Trailing 4 quarters",1,quarters)
    f.line(1,"Current account relative to matched GDP",quarters,[d("current_account_gdp","Quarter / GDP",2,quarters),(a[0],[None]*3+a[1][:-3],a[2])],"Percent of nominal GDP; negative = deficit",zero=True,fmt=pc,freq="quarterly")
    f.save(out/"07_current_account.svg")
    f=Figure("External liabilities grew faster than external assets",
             "US international investment position · Q1 2019–Q3 2026, quarter-end market values",
             ["Source: BEA IIP Table 1.1, Dec 18 via FRED; US external financial assets, liabilities, net position; Q3 preliminary.",
              "Net position = assets less liabilities. Stock reflects transactions, price changes, FX changes and other adjustments.",
              "Stock / annualized current-quarter GDP (CH-01), not debt-service ratio. Negative position does not imply imminent loss of funding."])
    f.line(0,"Gross financial assets, liabilities and net position",quarters,[s(k,l,c,quarters,1e6) for k,l,c in [("IIPUSASSQ","US assets abroad",0),("IIPUSLIAQ","US liabilities",1),("IIPUSNETIQ","Net position",2)]],"Nominal USD trillion, end quarter",zero=True,fmt=tr,freq="quarterly")
    f.line(1,"Net international investment position relative to GDP",quarters,[d("niip_gdp","NIIP / GDP",2,quarters)],"Percent of annualized nominal GDP",zero=True,fmt=pc,freq="quarterly")
    f.save(out/"08_external_position.svg")
    ps=[f"{y}-01-01" for y in range(2019,2026)]
    f=Figure("New foreign investment rebounded but was mostly acquisitions",
             "BEA directional historical-cost positions and first-year expenditures · annual, selected 2019–25",
             ["Source: BEA Direct Investment by Country and Industry original releases; BE-13 New Foreign Direct Investment releases.",
              "Panel A end-year historical cost, selected dated vintages (2020 revised in 2022); distinct from IIP market value.",
              "Panel B first-year spending, selected vintages (2024 revised; 2025 initial). Acquisition of existing firms is not new capacity."])
    f.line(0,"Historical-cost direct investment positions",ps,[s("fdi_out","US outward",1,ps),s("fdi_in","Foreign inward",0,ps)],"USD trillion, end-year",zero=True,fmt=tr,freq="annual")
    f.line(1,"New inward investment expenditures",ps,[s("fdi_new_total","All first-year",1,ps),s("fdi_new_acq","Acquisitions",0,ps),s("fdi_new_est","Establishment",2,ps),s("fdi_new_exp","Expansion",3,ps)],"Nominal USD billion, first-year spending",zero=True,fmt=bn,freq="annual")
    f.save(out/"09_direct_investment.svg")
    ticm=[p for p in months if "2025-10-01"<=p<="2026-10-01"]
    f=Figure("Foreign Treasury holdings remained high; composition shifted",
             "US Treasury Bulletin quarterly context and TIC monthly selected holders · 2019–26",
             ["Source: Treasury Bulletin FDHBFIN, Dec 17 (through Q2 2026); TIC Table 5, Dec 15 (through Oct 2026).",
              "Separate reports and valuation treatment; do not splice. TIC country designations may reflect custody rather than ultimate owner.",
              "TIC Oct 2026 total USD 9.326T, official USD 3.701T (39.7%); selected holder economies below, not exhaustive."])
    f.line(0,"Federal debt held by foreign and international investors",quarters,[s("FDHBFIN","Treasury Bulletin",1,quarters,1000)],"Nominal USD trillion, quarter-end",zero=True,fmt=tr,freq="quarterly")
    f.line(1,"Selected foreign holdings of Treasury securities",ticm,[s("tic_holdings",l,c,ticm,1000,g) for g,l,c in [("JP","Japan",1),("GB","United Kingdom",0),("CN","Mainland China",2),("BE","Belgium",3),("KY","Cayman Islands",4)]],"USD trillion, end-month (TIC)",zero=True,fmt=tr)
    ticks(f,1,ticm,[0,6,9,12],["Oct 2025","Apr 2026","Jul 2026","Oct 2026"])
    f.save(out/"10_treasury_holders.svg")
    ys=[f"{y}-01-01" for y in range(2022,2026)]
    f=Figure("Growth and price dynamics diverged across major economies",
             "IMF WEO prior-year staff estimates, as published in Oct 2023–26 · calendar years 2022–25",
             ["Source: IMF WEO October 2023, 2024, 2025 and 2026 Annex Tables 1.1.1–1.1.3; prior completed year only.",
              "Annually changing vintage, not restated common-vintage history. India fiscal-year estimates separately in data; not mixed here.",
              "Real GDP growth in national volume terms; annual average consumer price inflation, not December-over-December."])
    for i,(k,title) in enumerate([("growth","Real GDP growth"),("inflation","Consumer price inflation")]):
        f.line(i,title,ys,[s("weo_"+k,l,c,ys,g=g) for g,l,c in [("US","United States",1),("EA","Euro area",0),("CN","China",2),("JP","Japan",3),("KR","South Korea",4),("CA","Canada",5)]],"Annual percent change",zero=True,fmt=pc,freq="annual")
    f.save(out/"11_global_history.svg")
    f=Figure("2027 growth expectations vary; they are not outcomes",
             "CONDITIONAL PROJECTIONS · IMF October 2026 and OECD December 2026 · calendar years",
             ["Source: IMF WEO October 2026 Annex Tables; OECD Economic Outlook Vol. 2026 Issue 2 country narrative.",
              "Both panels are forecasts, including the 2026 full year; not actuals. Differing assumptions and publication dates.",
              "India FY projections are retained separately (April–March); excluded from calendar-year chart. No observatory forecast."])
    for i,p in enumerate(["2026-01-01","2027-01-01"]):
        f.bar(i,p[:4]+" real GDP growth projection",[(l+" · "+name,v(k,p,g),COLORS[c]) for g,l in [("US","US"),("EA","Euro area"),("CN","China"),("CA","Canada"),("KR","Korea")] for k,name,c in [("weo_growth","IMF",1),("oecd_growth","OECD",0)]],"Percent change, conditional projection",fmt=pc)
    f.save(out/"12_global_projections.svg")
    p="2024-01-01"
    f=Figure("The US led several peers in 2024 output-per-hour growth",
             "OECD Compendium of Productivity Indicators 2026 · total economy, selected OECD countries",
             ["Source: OECD 2026 Compendium, summary chart and Chapter 2 text. 2024 latest comparable year in selected report.",
              "Growth in real GDP/hour; level in constant 2020 USD purchasing power parities. Neither is wage, nor BLS nonfarm-business output/hour.",
              "Ireland's GDP/hour is affected by multinational income and GDP/GNI difference; selected countries are not an exhaustive ranking."])
    f.bar(0,"Annual growth in real GDP per hour worked",[bar("oecd_productivity_growth",p,l,c,g) for g,l,c in [("PL","Poland",0),("DK","Denmark",0),("US","United States",1),("KR","South Korea",0),("DE","Germany",2),("GB","United Kingdom",2),("JP","Japan",2)]],"Percent, 2024",fmt=pc)
    f.bar(1,"GDP per hour worked, purchasing-power-adjusted levels",[bar("oecd_productivity_level",p,l,c,g) for g,l,c in [("IE","Ireland",3),("NO","Norway",0),("DK","Denmark",0),("US","United States",1),("CO","Colombia",0)]],"Constant 2020 PPP USD per hour",fmt=lambda x:f"{x:.1f}")
    f.save(out/"13_productivity.svg")

    p="2025-01-01"
    f=Figure("US and Canada had higher gross debt than Mexico",
             "IMF Western Hemisphere REO · 2025 general-government fiscal estimates, October 2026 vintage",
             ["Source: IMF October 2026 Regional Economic Outlook, Western Hemisphere, Appendix Table 1.2.",
              "General government, not US Treasury federal-only debt. National institutional coverage and conventions differ.",
              "Primary balance excludes interest; negative = deficit. Conditional 2026–28 projections retained separately in the evidence."])
    for i,(code,title) in enumerate([("reo_gov_debt","Gross general-government debt"),("reo_primary_balance","General-government primary balance")]):
        f.bar(i,title,[bar(code,p,l,c,g) for g,l,c in [("US","United States",1),("CA","Canada",0),("MX","Mexico",2)]],"Percent of GDP, 2025 estimate",fmt=pc)
    f.save(out/"14_regional_fiscal.svg")
