"""CH-07 chart views; shared standalone deterministic SVG primitives."""
from tools.charting import Figure, COLORS

Q3,NOV,OCT="2026-07-01","2026-11-01","2026-10-01"
COS=("AMZN","GOOG","META","MSFT")
NAMES={"AMZN":"Amazon","GOOG":"Alphabet","META":"Meta","MSFT":"Microsoft","FOUR":"Four-company total"}

def draw_charts(out,ix,corp,observations,corp_ix):
    def v(s,p):
        r=ix.get((s,p));return float(r["value"]) if r and r["value"] else None
    def dates(s,first="2019-01-01"):
        return sorted(p for sid,p in ix if sid==s and p>=first)
    def pct(s,p,b):
        a,z=v(s,p),v(s,b);return 100*(a/z-1) if a is not None and z is not None and z>0 else None
    def group(s,l,c,ds,base=None,scale=1):
        return l,[(100+pct(s,p,base) if pct(s,p,base) is not None else None) if base else (v(s,p)/scale if v(s,p) is not None else None) for p in ds],COLORS[c]
    def cv(co,y,m):
        x=corp.get((co,y,m));return x[0] if x else None
    def cgroup(co,m,c,ys,scale=1000):
        return NAMES[co],[cv(co,int(p[:4]),m)/scale if cv(co,int(p[:4]),m) is not None else None for p in ys],COLORS[c]
    q=dates("PNFIC1");m=dates("INDPRO");c=dates("PRMFGCONS")
    fig=Figure("Where U.S. private investment is growing","BEA real fixed investment · quarterly 2019–2026 Q3 · chained 2017 dollars at SA annual rates",
        ["Source: BEA December 23, 2026 GDP third estimate, via FRED; GDP reused from CH-01.",
         "Each series independently indexed to 2019 Q3. Chained-dollar components do not add.",
         "Information-processing equipment and software overlaps equipment and IP products; no AI-specific allocation."])
    a=[("gdp_real","Real GDP",4),("PNFIC1","Nonresidential",0),("PRFIC1","Residential",2)]
    fig.line(0,"Total real GDP and private fixed investment",q,[group(s,l,k,q,"2019-07-01") for s,l,k in a],"2019 Q3 = 100",freq="quarterly")
    a=[("B009RX1Q020SBEA","Structures",2),("Y033RX1Q020SBEA","Equipment",0),("Y001RX1Q020SBEA","IP products",1),("A679RX1Q020SBEA","Info equip. + software",3)]
    fig.line(1,"Nonresidential components (overlapping)",q,[group(s,l,k,q,"2019-07-01") for s,l,k in a],"2019 Q3 = 100",freq="quarterly")
    fig.save(out/"01_real_investment.svg")

    fig=Figure("Industrial production, capacity and use","Federal Reserve G.17 · U.S. monthly Jan 2019–Nov 2026 · seasonally adjusted",
        ["Source: Federal Reserve December 16, 2026 G.17 release via FRED (INDPRO, IPMAN, CAPGMFS, TCU, MCUMFN).",
         "Production indexes use 2022 output = 100; capacity is expressed on that output scale, not rebased to own 2022.",
         "Utilization is output / estimated capacity. Latest readings preliminary; neither index measures payroll jobs."])
    a=[("INDPRO","Total output",0),("IPMAN","Manufacturing output",1),("CAPGMFS","Manufacturing capacity",2)]
    fig.line(0,"Physical production and capacity",m,[group(s,l,k,m) for s,l,k in a],"Index 2022 = 100")
    fig.line(1,"Capacity utilization",m,[group("TCU","Total industry",0,m),group("MCUMFN","Manufacturing",1,m)],"Percent",fmt=lambda x:f"{x:.1f}%")
    fig.save(out/"02_industrial_capacity.svg")

    fig=Figure("Technology manufacturing is not one industry","Federal Reserve industrial production · United States · Jan 2019–Nov 2026, seasonally adjusted",
        ["Source: Federal Reserve G.17, December 16, 2026, via FRED; IPMAN, IPG334S, IPG3344S, IPG3341S.",
         "Computer/peripheral (NAICS 3341) and semiconductor/electronic components (3344) are subsets of NAICS 334.",
         "Indexes measure real production, not imported chips, revenues, capacity additions, or jobs."],panels=1)
    a=[("IPMAN","All manufacturing",4),("IPG334S","Computer/electronic",0),("IPG3344S","Semis + components",1),("IPG3341S","Computers/peripherals",2)]
    fig.line(0,"Production indexes",m,[group(s,l,k,m) for s,l,k in a],"Index 2022 = 100")
    fig.save(out/"03_technology_production.svg")

    fig=Figure("Construction spending has diverged sharply","Census value put in place · U.S. nominal USD billions, seasonally adjusted annual rate",
        ["Sources: Census Dec 1, 2026 construction report via FRED; private detailed SA table October 2026.",
         "Total office (public + private, CH-05) is distinct from private office. Data center is nested in private office.",
         "Detailed private table includes only captured dates (October 2025 and June–October 2026).",
         "Annualized rates are not year-to-date or monthly outlays; building construction excludes standalone IT equipment."],panels=3)
    a=[("TTLCONS","Total construction",4),("PNRESCONS","Private nonresidential",0),("TLRESCONS","Total residential",1)]
    fig.line(0,"Broad construction spending, 2019–Oct 2026",c,[group(s,l,k,c,scale=1000) for s,l,k in a],"USD billion SAAR",fmt=lambda x:f"${x:,.1f}B")
    a=[("PRMFGCONS","Private manufacturing",2),("TLOFCONS","Total office",0),("TLCOMCONS","Total commercial",4)]
    fig.line(1,"Selected sectors, 2019–Oct 2026",c,[group(s,l,k,c,scale=1000) for s,l,k in a],"USD billion SAAR",fmt=lambda x:f"${x:,.1f}B")
    a=[("private_data_center","Private data center",0),("private_general_office","Private general office",2),("PRMFGCONS","Private manufacturing",2),("private_computer_electronic_electrical_manufacturing","Private computer/electrical mfg",3),("private_electric","Private electric power",1)]
    fig.bar(2,"October 2026 vs October 2025",[(f"{l} (${v(s,OCT)/1000:.1f}B)",pct(s,OCT,"2025-10-01"),COLORS[k]) for s,l,k in a],"12-month percent change",fmt=lambda x:f"{x:+.1f}%")
    fig.save(out/"04_construction_divergence.svg")

    fig=Figure("Business intentions versus actual establishment formation","U.S. Census BFS and BLS BED · applications monthly, establishment births/deaths quarterly",
        ["Sources: Census November 2026 BFS (via FRED); BLS Oct 28, 2026 BED table 8 (through 2026 Q1 births).",
         "High-propensity applications are a subset of EIN applications, not actual firms or establishments.",
         "BED counts private payroll establishments; deaths unavailable for the latest three quarters, not zero."],panels=2)
    b=dates("BABATOTALSAUS");d=dates("bed_births_thousands")
    fig.line(0,"New business applications, Jan 2019–Nov 2026",b,[group("BABATOTALSAUS","All applications",0,b,scale=1000),group("BAHBATOTALSAUS","High propensity",1,b,scale=1000)],"Thousands of applications, SA",fmt=lambda x:f"{x:.1f}k")
    fig.line(1,"Employer establishment births/deaths, 2019 Q1–2026 Q1",d,[group("bed_births_thousands","Births",0,d),group("bed_deaths_thousands","Deaths",2,d)],"Thousands of establishments, SA",freq="quarterly",fmt=lambda x:f"{x:.0f}k")
    fig.save(out/"05_business_dynamics.svg")

    fig=Figure("Manufactured goods and equipment demand","Census new orders · U.S. nominal monthly flows, Jan 2019–Nov 2026 · seasonally adjusted",
        ["Source: Census M3 advance durable goods report December 23, 2026 via FRED (DGORDER, NEWORDER).",
         "Core capital goods = nondefense excluding aircraft; subset of durable goods, not all capital expenditure.",
         "Orders are nominal contracts (not shipments, realized production, or GDP fixed investment)."],panels=1)
    fig.line(0,"Durable goods and core capital goods orders",dates("DGORDER"),[group("DGORDER","Durable goods",4,dates("DGORDER"),scale=1000),group("NEWORDER","Core capital goods",0,dates("DGORDER"),scale=1000)],"USD billion per month",fmt=lambda x:f"${x:,.1f}B")
    fig.save(out/"06_capital_goods_orders.svg")

    ys=[f"{y}-01-01" for y in range(2019,2027)]
    fig=Figure("Four hyperscalers' global cash capital spending","Matched January–September periods · 2019–2026 · nominal USD billions",
        ["Source: issuer SEC 10-Q/10-K cash flow statements, cohort Amazon, Alphabet, Meta, Microsoft.",
         "Microsoft calendarized: June FY minus prior July–December half plus July–September quarter.",
         "Positive cash PP&E purchase amounts; excludes noncash lease additions, principal and asset-sale proceeds.",
         "Meta 2019–20 labels purchases net (historical comparison approximate); consolidated global, not US/AI-only."])
    fig.line(0,"Reported cash PP&E purchases by issuer",ys,[cgroup(co,"capex",i,ys) for i,co in enumerate(COS)],"USD billion, January–September",freq="annual",zero=True,fmt=lambda x:f"${x:.1f}B")
    fig.line(1,"Four-company cash PP&E and operating cash flow",ys,[("Cash PP&E",[cv("FOUR",int(p[:4]),"capex")/1000 for p in ys],COLORS[2]),("Operating cash flow",[cv("FOUR",int(p[:4]),"ocf")/1000 for p in ys],COLORS[0])],"USD billion, January–September",freq="annual",zero=True,fmt=lambda x:f"${x:.1f}B")
    fig.save(out/"07_hyperscaler_cash_capex.svg")

    fig=Figure("A capital-intensive expansion, with uneven cash coverage","Global consolidated issuers · matched January–September periods · 2019–2026",
        ["Source: Amazon, Alphabet, Meta and Microsoft SEC filings. Microsoft FY − H1 + September quarter.",
         "FCF proxy = operating cash flow minus cash PP&E purchases; not each company's reported FCF.",
         "Meta 2019–20 uses net PP&E label; lease payments and noncash additions excluded from cash PP&E."],panels=3)
    fig.line(0,"Cash PP&E intensity",ys,[cgroup(co,"capex_revenue_pct",i,ys,1) for i,co in enumerate(COS)],"Cash PP&E / revenue (%)",freq="annual",zero=True,fmt=lambda x:f"{x:.1f}%")
    fig.line(1,"Operating margins",ys,[cgroup(co,"operating_margin_pct",i,ys,1) for i,co in enumerate(COS)],"Operating income / revenue (%)",freq="annual",zero=True,fmt=lambda x:f"{x:.1f}%")
    fig.line(2,"Free cash flow proxy",ys,[cgroup(co,"fcf_proxy",i,ys) for i,co in enumerate(COS)],"USD billion, Jan–Sep",freq="annual",zero=True,fmt=lambda x:f"${x:.1f}B")
    fig.save(out/"08_profit_and_cash_coverage.svg")

    fig=Figure("Capital spending and workforce change are not the same","U.S. sector payroll jobs vs global issuer headcount · 2019–2026",
        ["Sources: BLS CES via FRED, accepted CH-03; SEC 10-Qs and Microsoft 10-K; Amazon Q3 results.",
         "Information and computer systems design are distinct industry scopes; payroll counts jobs, not people.",
         "Headcount global: September for Amazon, Alphabet, Meta; June for Microsoft (full-time only).",
         "Amazon includes full- and part-time excluding contractors/temp. Divergence is descriptive, not attribution."],panels=3)
    a=[("PAYEMS","Total nonfarm",4),("USINFO","Information",2),("CES6054150001","Computer systems design",1),("MANEMP","Manufacturing",3),("USCONS","Construction",0)]
    fig.bar(0,"U.S. industry payroll jobs: November year-over-year",[(l,pct(s,NOV,"2025-11-01"),COLORS[k]) for s,l,k in a],"Percent change",fmt=lambda x:f"{x:+.1f}%")
    def hc(co,y):
        d=f"{y}-{'06-30' if co=='MSFT' else '09-30'}"
        return float(observations[corp_ix[co,"headcount",d,d]]["value"])
    fig.bar(1,"Global headcount: matched 2025–2026 dates",[(NAMES[co]+f" ({hc(co,2026):,.0f})",100*(hc(co,2026)/hc(co,2025)-1),COLORS[i]) for i,co in enumerate(COS)],"Percent change",fmt=lambda x:f"{x:+.1f}%")
    fig.line(2,"Global issuer headcount trajectory (matched annual points)",ys,
             [(NAMES[co],[100*hc(co,int(p[:4]))/hc(co,2019) for p in ys],COLORS[i]) for i,co in enumerate(COS)],
             "2019 same month = 100",freq="annual")
    fig.save(out/"09_capital_labor_context.svg")
