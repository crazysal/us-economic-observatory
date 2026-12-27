"""Standalone SVG figures from CH-09 frozen observations."""
from tools.charting import Figure,COLORS

def draw_charts(out,by,get,win,partners,cash):
    def val(s,p,g="US"):return float(get(s,p,geo=g)["value"])
    def pct(a,b):return 100*(a/b-1)
    def dates(s,g="US"):return sorted(r["period_start"] for r in by[s,g])
    def group(s,l,c,ds,g="US",scale=1):
        ix={r["period_start"]:float(r["value"])/scale for r in by[s,g] if r["value"]}
        return l,[ix.get(p) for p in ds],COLORS[c]
    years=[f"{y}-01-01" for y in range(2019,2027)]
    mo=dates("bop_balance_total_monthly")
    fig=Figure("Goods deficits and services surpluses diverged","U.S. international trade · BOP basis · nominal USD billions, seasonally adjusted · through Oct 2026",
        ["Source: Census/BEA FT-900 Exhibit 1, Dec 8, 2026, and historical display through Oct 2026.",
         "Sign: negative balance = deficit; positive = surplus. Latest 2026 figures preliminary; matched Jan–Oct, no annualization.",
         "Goods and services trade balance is not the federal budget deficit or entire current account."])
    es=[("goods","Goods balance",2),("services","Services balance",0),("total","Total balance",1)]
    fig.line(0,"Monthly trade balance, January 2019–October 2026",mo,[group("bop_balance_"+s+"_monthly",l,c,mo,scale=1000) for s,l,c in es],"USD billion per month",zero=True,fmt=lambda v:f"{v:+.1f}B")
    fig.line(1,"Matched January–October balance in each year",years,[(l,[win("bop_balance_"+s,int(y[:4]))/1000 for y in years],COLORS[c]) for s,l,c in es],"USD billion, Jan–Oct",zero=True,freq="annual",fmt=lambda v:f"{v:+,.1f}B")
    fig.save(out/"01_trade_balance.svg")

    fig=Figure("Goods import composition shifted toward capital equipment","U.S. Census goods trade · SA · 2019–2026 matched Jan–Oct and real/nominal changes",
        ["Source: Census/BEA FT-900 Exhibit 6 and 10 (Dec 8, 2026) and historical SAIMP table.",
         "Real values are chained 2017 dollars, not physical quantities; components are nonadditive. Nominal categories are end-use groups.",
         "Capital excludes vehicles; consumer excludes vehicles. Industrial supplies include petroleum. 2026 preliminary."])
    cats=[("capital","Capital goods",0),("consumer","Consumer goods",2),("industrial","Industrial supplies",1),("auto","Automotive",4),("food","Food/feed/beverages",3),("other","Other goods",5)]
    fig.line(0,"Matched Jan–Oct nominal import values by end use",years,[(l,[win("import_"+s,int(y[:4]))/1000 for y in years],COLORS[c]) for s,l,c in cats],"USD billion, Jan–Oct",zero=True,freq="annual",fmt=lambda v:f"{v:,.1f}B")
    # show comparison as two small panels, consistent categories and ranges
    fig.bar(1,"Jan–Oct 2026 vs Jan–Oct 2025: nominal (N) and real (R)",[(l+" (N)",pct(win("import_"+s,2026),win("import_"+s,2025)),COLORS[1]) for s,l in [("all","Total"),("capital","Capital"),("consumer","Consumer"),("industrial","Industrial")]]+[(l+" (R)",pct(win("real_import_"+s,2026),win("real_import_"+s,2025)),COLORS[0]) for s,l in [("all","Total"),("capital","Capital"),("consumer","Consumer"),("industrial","Industrial")]],"Change, percent",fmt=lambda x:f"{x:+.1f}%")
    fig.save(out/"02_import_mix.svg")

    comp=[("computers","Computers"),("computer_accessories","Computer accessories"),("semiconductors","Semiconductors"),("telecom_equipment","Telecom equipment"),("electric_apparatus","Electric apparatus"),("generators","Generators/accessories"),("pharma","Pharmaceuticals"),("crude_oil","Crude oil"),("copper","Copper")]
    fig=Figure("Computer equipment dominates import value growth","U.S. selected Census end-use commodity imports · SA, nominal USD · January–October 2025/26",
        ["Source: Census/BEA FT-900 Exhibit 8, Dec 8, 2026. Values represent imports, not spending by specific domestic firms.",
         "The first four categories are distinct but not exclusively AI equipment. Selected categories are not the whole economy.",
         "Copper and crude are dollar values, not mineral content or barrels; pharmaceutical composition may shift."])
    fig.bar(0,"Cumulative import value, Jan–Oct 2026",[(l,val("commodity_"+s,"2026-01-01")/1000,COLORS[1]) for s,l in comp],"Nominal USD billion",fmt=lambda x:f"${x:,.1f}B")
    fig.bar(1,"Dollar increase/decrease from Jan–Oct 2025",[(l,(val("commodity_"+s,"2026-01-01")-val("commodity_"+s,"2025-01-01"))/1000,COLORS[0] if val("commodity_"+s,"2026-01-01")>=val("commodity_"+s,"2025-01-01") else COLORS[2]) for s,l in comp],"Nominal USD billion",fmt=lambda x:f"{x:+,.1f}B")
    fig.save(out/"03_import_commodities.svg")

    cc=[("MX","Mexico"),("CA","Canada"),("CN","China"),("TW","Taiwan"),("VN","Vietnam"),("IN","India")]
    ix={(r["partner"],r["period_start"][:4]):r for r in partners}
    fig=Figure("U.S. goods import origins are shifting","Six selected trading partners · Census customs goods imports, NSA · matched January–October",
        ["Source: Census country goods-trade tables through Oct 2026 and Dec 8 FT-900 Exhibit 14 worldwide totals.",
         "Country of origin does not identify upstream components, ownership, rerouting or dependency. Six-country cohort, not a ranking.",
         "Shares use worldwide general customs imports, not BOP or consumption-import denominators. 2026 preliminary."])
    fig.line(0,"Nominal goods imports by partner, Jan–Oct 2019–26",years,[(l,[float(ix[g,y[:4]]["imports_usd_million"])/1000 for y in years],COLORS[i]) for i,(g,l) in enumerate(cc)],"USD billion, Jan–Oct",zero=True,freq="annual",fmt=lambda v:f"${v:,.1f}B")
    fig.bar(1,"Share of worldwide goods imports: change in percentage points",[(l+f" ({float(ix[g,'2026']['world_import_share_pct']):.1f}% in 2026)",float(ix[g,"2026"]["world_import_share_pct"])-float(ix[g,"2025"]["world_import_share_pct"]),COLORS[i]) for i,(g,l) in enumerate(cc)],"2026 minus 2025, percentage points",fmt=lambda x:f"{x:+.2f} pp")
    fig.save(out/"04_import_origins.svg")

    fig=Figure("Realized customs rates vary with products and mix","Secondary customs-based estimates · October 2026 · distinct from Treasury cash receipts",
        ["Sources: ETRX-US Oct 2026 print (Dec 9, CC BY 4.0); PWBM Dec 17, 2026 analysis of USITC DataWeb.",
         "ETRX excludes HS98/99; 6.56% = $23.70B calculated duty / $361.29B consumption-import customs value (rounded).",
         "PWBM groups/scope differ, including December recoding. Rates are not statutory schedules, cash receipts or incidence."])
    fig.bar(0,"Effective customs rates: ETRX first prints; PWBM October 2026",[(l,val(s,p),COLORS[c]) for s,p,l,c in [
        ("etrx_duty_rate","2025-10-01","ETRX Oct 2025",1),("etrx_duty_rate","2026-10-01","ETRX Oct 2026",0),
        ("pwbm_rate","2026-10-01","PWBM overall",4),("pwbm_other_rate","2026-10-01","PWBM excluding AI hardware",4),
        ("pwbm_china_rate","2026-10-01","PWBM China",2),("pwbm_steel_rate","2026-10-01","PWBM steel/aluminum",2),
        ("pwbm_auto_rate","2026-10-01","PWBM automotive",2),("pwbm_computer_rate","2026-10-01","PWBM computers/chips",0)]],"Percent calculated duty / customs value",fmt=lambda x:f"{x:.2f}%")
    fig.bar(1,"PWBM AI-related computing hardware share of scoped imports",[(f"October {y}",val("pwbm_ai_share",f"{y}-10-01"),COLORS[0]) for y in (2024,2025,2026)],"Percent of PWBM customs import value",fmt=lambda x:f"{x:.1f}%")
    fig.save(out/"05_realized_tariffs.svg")

    fig=Figure("Net customs duty cash receipts fell in FY2026","U.S. Treasury net customs duty receipts · USD billions, NSA, fiscal years",
        ["Source: U.S. Treasury Monthly Treasury Statement Table 7/9, Sept 2019–26 vintages and Nov 2026.",
         "Cash net of refunds; negative months are valid; receipts are not calculated duties at customs entry.",
         "FY2027 only Oct–Nov. No tariff-rate ratio calculated using Treasury cash."])
    fy=[f"{y-1}-10-01" for y in range(2019,2027)]
    fig.bar(0,"Completed fiscal years ending September",[(f"FY{int(p[:4])+1}",val("customs_cash_fy",p)/1000,COLORS[1]) for p in fy],"Net cash receipts, USD billion",fmt=lambda x:f"${x:,.1f}B")
    ds=dates("customs_cash_monthly")
    fig.line(1,"Monthly net receipts, Oct 2024–Nov 2026",ds,[group("customs_cash_monthly","Net cash receipts",0,ds,scale=1000)],"USD billion per month",zero=True,fmt=lambda x:f"${x:,.1f}B")
    fig.save(out/"06_customs_cash.svg")

    fig=Figure("Imported fuel prices surged; duties are excluded","U.S. BLS import price indexes · NSA · December 17, 2026 release / accepted CH-06",
        ["Source: BLS Import and Export Price Index news release Dec 17, 2026; all-import index IR from accepted CH-06.",
         "Import price index excludes duties; not a tariff-inclusive landed cost, retail price or measure of physical import volume.",
         "Index history in original units, not summed; 12-month changes use publisher release and are subject to revision."])
    ds=[p for p in dates("IR") if p>="2019-01-01"]
    fig.line(0,"All-import price index, Jan 2019–Nov 2026",ds,[group("IR","All commodities",1,ds)],"Index 2000 = 100",fmt=lambda x:f"{x:.1f}")
    fig.bar(1,"November 2026 12-month import price change",[(l,val(s,"2026-11-01"),COLORS[c]) for s,l,c in [("import_all_yoy_release","All imports",1),("import_fuel_yoy_release","Fuel",2),("import_nonfuel_yoy_release","Nonfuel",0)]],"Percent change from Nov 2025",fmt=lambda x:f"{x:+.1f}%")
    fig.save(out/"07_import_prices.svg")

    fig=Figure("Mineral dependence is commodity-specific","U.S. net import reliance, 2025 estimates · selected mineral inputs and direct import origins",
        ["Source: USGS Mineral Commodity Summaries 2026 v1.2 (April 2026), salient tables and Figure 2.",
         "Net reliance = net imports adjusted as specified / consumption; gallium uses reported consumption. Lithium >50% is a bound.",
         "Import-source shares refer to 2021–24 forms shown; not mine origin, foreign ownership, or share of domestic consumption."])
    dep=[("graphite","Natural graphite"),("gallium","Gallium"),("manganese","Manganese"),("titanium","Titanium sponge"),("potash","Potash"),("antimony","Antimony metal/oxide"),("cobalt","Cobalt"),("rare_earth","Rare-earth compounds/metals"),("copper","Copper"),("nickel","Nickel")]
    fig.bar(0,"Net import reliance, 2025 (lithium >50%; exact value withheld)",[(l,val("mineral_"+s+"_reliance","2025-01-01"),COLORS[1]) for s,l in dep],"Percent of specified consumption",fmt=lambda x:f"{x:.0f}%",lim=(0,117))
    orig=[("rare_earth","CN","Rare earths / China"),("copper","CL","Refined copper / Chile"),("lithium","CL","Lithium / Chile"),("graphite","CN","Natural graphite / China"),("nickel","CA","Primary nickel / Canada"),("lithium","AR","Lithium / Argentina"),("gallium","CA","Gallium metal / Canada"),("cobalt","NO","Cobalt / Norway")]
    fig.bar(1,"Selected direct import-source shares, 2021–24",[(l,val("mineral_"+s+"_origin","2021-01-01",g),COLORS[0]) for s,g,l in orig],"Percent of specified mineral imports",fmt=lambda x:f"{x:.0f}%")
    fig.save(out/"08_mineral_dependence.svg")

    fig=Figure("Domestic mining is not domestic processing","U.S. rare-earths and copper physical supply · USGS 2021–25 · 2025 estimated",
        ["Source: USGS Mineral Commodity Summaries 2026 v1.2, Rare Earths and Copper salient statistics.",
         "Rare earth quantities in metric tons REO equivalent; concentrates and downstream compounds/metals not additive.",
         "Copper refined imports and apparent consumption differ from mine output; content not ore gross weight. No 2026 data."],panels=2)
    ds=[f"{y}-01-01" for y in range(2021,2026)]
    fig.line(0,"Rare earths: output at different stages (REO equivalent)",ds,[group("mineral_rare_earth_"+s,l,c,ds) for s,l,c in [("mine","Mine concentrates",1),("processed","Compounds/metals output",0),("imports","Compounds imports",2)]],"Metric tons REO equivalent",zero=True,freq="annual",fmt=lambda x:f"{x:,.0f} t")
    fig.line(1,"Copper: recoverable mine output vs refined imports",ds,[group("mineral_copper_"+s,l,c,ds) for s,l,c in [("mine","Mine output",1),("imports","Refined imports",2),("consumption","Apparent consumption",0)]],"Thousand metric tons copper content",zero=True,freq="annual",fmt=lambda x:f"{x:,.0f} kt")
    fig.save(out/"09_mineral_physical.svg")
