"""Standalone SVG figures; deterministic, editable text, no external assets."""
from html import escape
from math import floor, ceil, log10
from statistics import mean

COLORS=("#137C80","#364A91","#C26727","#99648A","#607284","#2D875C")
NAVY="#172b3a"; GRID="#dce4e8"

def date_label(p,freq):
    if freq=="annual": return p[:4]
    if freq=="quarterly": return f"{p[:4]} Q{(int(p[5:7])-1)//3+1}"
    return p[:7]

def tx(x,y,s,size=13,weight="normal",anchor="start",color=NAVY):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'

def ln(x1,y1,x2,y2,c=GRID,w=1):
    return f'<line x1="{x1:.1f}" x2="{x2:.1f}" y1="{y1:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"/>'

class Figure:
    def __init__(self,title,subtitle,foot,panels=2):
        self.h=130+panels*290+len(foot)*19
        self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{self.h}" viewBox="0 0 1000 {self.h}">',
                '<rect width="100%" height="100%" fill="#fff"/>',
                '<g font-family="Arial, Helvetica, sans-serif">',tx(26,38,title,25,"bold"),tx(26,62,subtitle,15)]
        self.foot=foot;self.panels=panels
    def line(self,i,title,dates,groups,unit,zero=False,lim=None,fmt=lambda v:f"{v:.1f}",freq="monthly"):
        # groups: (label, values, color). Missing values break lines.
        top=111+i*290;bottom=top+210;x0=75;x1=700
        self.s += [tx(26,top-21,title,17,"bold"),tx(x0,top-3,unit,12)]
        vals=[v for _,vs,_ in groups for v in vs if v is not None]
        lo=min(vals);hi=max(vals)
        if zero:lo=min(lo,0);hi=max(hi,0)
        raw=(hi-lo)/5 or 1
        mag=10**floor(log10(raw))
        step=next((z*mag for z in (1,2,2.5,5,10) if z*mag>=raw),10*mag)
        low=floor(lo/step)*step;high=ceil(hi/step)*step
        if lim:low,high,step=lim
        def x(j):return x0+(x1-x0)*j/(len(dates)-1)
        def y(v):return bottom-(bottom-top)*(v-low)/(high-low)
        for j in range(round((high-low)/step)+1):
            v=low+j*step;self.s += [ln(x0,y(v),x1,y(v), "#8698a3" if abs(v)<1e-9 else GRID),tx(x0-8,y(v)+4,f"{v:g}",11,anchor="end")]
        for j,p in enumerate(dates):
            if freq=="annual" or p.endswith("-01-01"):
                self.s += [ln(x(j),bottom,x(j),bottom+5),tx(x(j),bottom+19,p[:4],11,anchor="middle")]
        for n,(label,vs,c) in enumerate(groups):
            # Draw contiguous segments; no bridge across missing observations.
            seg=[]
            for j,v in enumerate(vs+[None]):
                if v is None:
                    if len(seg)>1:self.s.append(f'<polyline points="{" ".join(seg)}" stroke="{c}" stroke-width="2.2" fill="none" stroke-linejoin="round"/>')
                    seg=[]
                else:
                    seg.append(f"{x(j):.2f},{y(v):.2f}")
            j=next(j for j in range(len(vs)-1,-1,-1) if vs[j] is not None)
            self.s.append(f'<circle cx="{x(j):.2f}" cy="{y(vs[j]):.2f}" r="3.3" fill="{c}"/>')
            yy=top+15+n*31
            self.s += [ln(721,yy-4,741,yy-4,c,3),tx(748,yy,label,13,"bold"),
                       tx(748,yy+15,f"{date_label(dates[j],freq)}: {fmt(vs[j])}",12,color=c)]
    def bar(self,i,title,rows,unit,fmt=lambda v:f"{v:+.1f}",lim=None):
        top=111+i*290;bottom=top+210;x0=304;x1=920
        self.s += [tx(26,top-21,title,17,"bold"),tx(x0,top-3,unit,12)]
        lo=min(0,min(v for _,v,_ in rows));hi=max(0,max(v for _,v,_ in rows))
        if lim:lo,hi=lim
        else:
            pad=(hi-lo)*.16 or 1;lo-=pad;hi+=pad
        def x(v):return x0+(v-lo)*(x1-x0)/(hi-lo)
        self.s.append(ln(x(0),top,x(0),bottom,"#8495a1",1.3))
        raw=(hi-lo)/5 or 1
        mag=10**floor(log10(raw))
        step=next((z*mag for z in (1,2,2.5,5,10) if z*mag>=raw),10*mag)
        for j in range(ceil(lo/step),floor(hi/step)+1):
            tick=j*step
            self.s += [ln(x(tick),bottom,x(tick),bottom+5),tx(x(tick),bottom+19,f"{tick:g}",11,anchor="middle")]
        dy=(bottom-top)/len(rows)
        for j,(label,v,c) in enumerate(rows):
            y=top+(j+.5)*dy
            self.s += [tx(26,y+4,label,13),f'<rect x="{min(x(0),x(v)):.1f}" y="{y-min(9,dy*.32):.1f}" width="{abs(x(v)-x(0)):.1f}" height="{2*min(9,dy*.32):.1f}" fill="{c}"/>',
                       tx(x(v)+(6 if v>=0 else -6),y+4,fmt(v),12,"bold","start" if v>=0 else "end",c)]
    def save(self,path):
        y=111+self.panels*290
        self.s.append(ln(26,y-18,974,y-18))
        for i,line in enumerate(self.foot):
            self.s.append(tx(26,y+i*19,line,12,color="#526674"))
        path.write_text("\n".join(self.s+["</g></svg>"])+"\n")

def draw_charts(out,panel,monthly,quarterly):
    md={r["period_start"]:r for r in monthly};qd={r["period_start"]:r for r in quarterly}
    m=sorted(p for p in md if p>="2019-01-01")
    q=sorted(p for p in qd if p>="2019-01-01")
    a=[f"{y}-01-01" for y in range(2019,2026)]
    ny=[f"{y}-07-01" for y in range(2019,2027)]
    def g(s,label,dates,color=0,scale=1):
        return label,[panel[s].get(p)*scale if panel[s].get(p) is not None else None for p in dates],COLORS[color]
    def d(s,label,dates,source,color=0,scale=1):
        return label,[float(source[p][s])*scale if source[p][s] else None for p in dates],COLORS[color]
    def index(s,label,dates,color=0,base="2019-11-01"):
        return g(s,label,dates,color,100/panel[s][base])
    pct=lambda x:f"{x:.1f}%"
    usd=lambda x:f"${x:,.1f}"
    cutoff="Cutoff: Dec 26, 2026 (Pacific). Latest BEA/Fed quarter or month subject to revision."
    f=Figure("U.S. purchasing power: nominal versus real","Monthly, Jan 2019–Nov 2026, seasonally adjusted • November 2019 = 100",[
        "Source: BEA Personal Income and Outlays, Dec 23, 2026 via FRED (A229RC0, A229RX0, DSPIC96, PCEC96, PCEPI).",
        "Income is disposable (after personal current taxes); real series are BEA chained 2017 dollars; rates annualized.",
        "Per-capita income is an aggregate average, not median household income. Latest values in December 2026 vintage.",
        cutoff])
    f.line(0,"Nominal per-person income, prices and real per-person income",m,[index("A229RC0","Nominal DPI per person",m,0),index("PCEPI","PCE price level",m,2),index("A229RX0","Real DPI per person",m,1)],"index")
    f.line(1,"Real aggregate income and spending vs income per person",m,[index("DSPIC96","Aggregate real DPI",m,0),index("PCEC96","Real consumption",m,2),index("A229RX0","Real DPI per person",m,1)],"index")
    f.save(out/"01_purchasing_power.svg")

    f=Figure("Consumption growth and the saving buffer","U.S. national accounts, monthly Jan 2019–Nov 2026; Q1 2019–Q3 2026 quarterly",[
        "Source: BEA via FRED: A229RX0Q048SBEA, A794RX0Q048SBEA (quarterly per resident); PSAVERT (monthly).",
        "Quarterly growth is change vs same quarter one year earlier, not annualized quarter-over-quarter growth.",
        "Saving rate = personal saving / DPI. 12-month mean is arithmetic, not a ratio of annual totals or % of households.",
        cutoff])
    f.line(0,"Real per-person consumption vs income, year-over-year",q,[d("real_pce_pc_q_yoy_pct","Real PCE / person",q,qd,2),d("real_dpi_pc_q_yoy_pct","Real DPI / person",q,qd,1)],"percent",zero=True,fmt=pct,freq="quarterly")
    f.line(1,"Personal saving rate",m,[g("PSAVERT","Monthly rate",m,0),d("saving_rate_12m_mean_pct","Trailing 12-month mean",m,md,2)],"percent of DPI",zero=True,fmt=pct)
    f.save(out/"02_consumption_saving.svg")

    f=Figure("Income composition and spending mix","U.S. nominal monthly flows, Jan 2019–Nov 2026 • seasonally adjusted annual rates",[
        "Source: BEA via FRED: PI, PCTR, W209RC1, PCE, PCES, PCEDG, PCEND; ratios of current-dollar levels.",
        "Income compensation and transfers are distinct components; remaining income includes other sources (not shown).",
        "Consumption includes imputed spending, including housing services; goods and services shares may round.",
        cutoff])
    f.line(0,"Composition of personal income",m,[d("compensation_share_personal_income_pct","Employee compensation",m,md,0),d("transfers_share_personal_income_pct","Current transfers",m,md,2)],"percent of personal income",zero=True,fmt=pct)
    f.line(1,"Composition of personal consumption expenditures",m,[d("services_share_pce_pct","Services",m,md,0),d("nondurables_share_pce_pct","Nondurable goods",m,md,1),d("durables_share_pce_pct","Durable goods",m,md,2)],"percent of PCE",zero=True,fmt=pct)
    f.save(out/"03_income_spending_mix.svg")

    f=Figure("Typical income and income inequality","Census CPS ASEC, calendar years 2019–2025 • U.S. estimates, not seasonally adjusted",[
        "Source: Census Income in the United States: 2025 (Sep 15, 2026); FRED MEHOINUSA672N, MEFAINUSA672N,",
        "MEPAINUSA672N, GINIALLRH. Real medians in 2025 C-CPI-U dollars; household/family/person universes differ.",
        "Gini: 0 = complete equality; 1 = complete concentration. Survey estimates; not 2026 income or BEA disposable income."])
    f.line(0,"Real annual median money income by unit",a,[g("MEHOINUSA672N","Household",a,0,.001),g("MEFAINUSA672N","Family",a,1,.001),g("MEPAINUSA672N","Person",a,2,.001)],"thousand 2025 USD",zero=True,fmt=lambda v:f"${v:,.1f}k",freq="annual")
    f.line(1,"Household money-income Gini ratio",a,[g("GINIALLRH","Gini",a,0)],"ratio",fmt=lambda v:f"{v:.3f}",freq="annual",lim=(.47,.51,.01))
    f.save(out/"04_median_income.svg")

    f=Figure("Aggregate wealth: market values versus purchasing power","U.S. quarterly end-period balances, Q1 2019–Q3 2026; not seasonally adjusted",[
        "Source: Federal Reserve Financial Accounts, Dec 10, 2026 (TNWBSHNO, TABSHNO, TLBSHNO, HNOCEA, HNOREMQ027S); BEA PCEPI.",
        "Combined households and nonprofits. Real proxy = nominal stock / quarter-end PCE price index × 100 (2017 dollars).",
        "Mark-to-market wealth is not spendable cash or median household wealth; liabilities/assets is a stock ratio.",
        cutoff],panels=3)
    f.line(0,"Net worth, nominal and PCE-adjusted proxy",q,[d("nominal_networth_hno_usd_trillion","Nominal USD",q,qd,0),d("pce_adjusted_networth_hno_2017usd_trillion","2017 USD proxy",q,qd,2)],"USD trillion",zero=True,fmt=lambda v:f"${v:.1f}tn",freq="quarterly")
    f.line(1,"Selected asset classes at market value",q,[g("HNOCEA","Corporate equities",q,2,1e-6),g("HNOREMQ027S","Real estate",q,0,1e-6)],"USD trillion, nominal",zero=True,fmt=lambda v:f"${v:.1f}tn",freq="quarterly")
    f.line(2,"Total liabilities as share of total assets",q,[d("liabilities_assets_pct","Liabilities / assets",q,qd,1)],"percent",zero=True,fmt=pct,freq="quarterly")
    f.save(out/"05_aggregate_wealth.svg")

    f=Figure("Who holds wealth? Aggregate shares and family medians","Distributional Financial Accounts (Q1 2019–Q3 2026) and triennial SCF surveys",[
        "Source: Federal Reserve DFA, Dec 18, 2026, and Changes in U.S. Family Finances 2022–2025, Table 2 (Oct 9, 2026).",
        "DFA shares are estimates from the newly incorporated 2025 SCF; quarters after Q3 2025 are modeled extrapolations.",
        "Top 10% = top 1% + 90th–99th percentile. Bottom 50% is a separate group. SCF family medians in 2025 dollars.",
        "Different measurement universes; median owner/renter wealth is an association, not causal effect of owning."])
    f.line(0,"Share of total net worth by wealth group",q,[d("wealth_share_top10_pct","Top 10%",q,qd,0),g("WFRBSN40188","50th–90th percentile",q,1),g("WFRBSB50215","Bottom 50%",q,2)],"percent",zero=True,fmt=pct,freq="quarterly")
    bars=[(label,panel[s][f"{y}-01-01"],COLORS[0 if y==2022 else 2]) for s,l in [("scf_networth_median","All families"),("scf_owner_median","Owner"),("scf_renter_median","Renter/other")] for y,label in [(2022,l+" 2022"),(2025,l+" 2025")]]
    f.bar(1,"Median family net worth by housing tenure, 2022 and 2025",bars,"thousand 2025 USD",fmt=lambda x:f"${x:,.1f}k")
    f.save(out/"06_wealth_distribution.svg")

    f=Figure("Debt growth: balances versus income","U.S. Consumer Credit Panel, matched third quarters 2019–2026 (as originally published)",[
        "Source: NY Fed Quarterly Report on Household Debt and Credit, Q3 press releases 2019–2026; BEA DSPI, Dec 23, 2026.",
        "© 2019–2026 Federal Reserve Bank of New York. Source facts subject to terms at newyorkfed.org/privacy/termsofuse.",
        "Observatory-derived debt/DPI = end-Q3 credit-report balances / mean of July–September nominal DPI (SAAR).",
        "Mixed universe benchmark; not borrower debt-to-income. 2026 mortgage reporting gap / re-reporting affects Q3 growth."],panels=3)
    f.line(0,"Total and mortgage balances",ny,[g("ny_total_balance","Total",ny,0),g("ny_mortgage_balance","Mortgage",ny,1)],"USD trillion, nominal",zero=True,fmt=lambda v:f"${v:.2f}tn",freq="annual")
    f.line(1,"Other major balances (separate scale)",ny,[g("ny_auto_balance","Auto",ny,2),g("ny_card_balance","Credit card",ny,3),g("ny_student_balance","Student",ny,4),g("ny_heloc_balance","HELOC",ny,5),g("ny_other_balance","Other",ny,1)],"USD trillion, nominal",zero=True,fmt=lambda v:f"${v:.2f}tn",freq="annual")
    f.line(2,"Total credit-report debt / annualized disposable income",ny,[d("ny_debt_annualized_dpi_pct","Debt / annualized DPI",ny,qd,0)],"percent",zero=True,fmt=pct,freq="annual")
    f.save(out/"07_debt_income.svg")

    f=Figure("Credit stress: delinquent balances and new transitions","U.S. Consumer Credit Panel, matched third quarters 2019–2026 (as originally published)",[
        "Source: NY Fed Quarterly Report on Household Debt and Credit, Q3 press release tables and report summaries.",
        "© 2019–2026 Federal Reserve Bank of New York. Source facts subject to terms at newyorkfed.org/privacy/termsofuse.",
        "Stock = percentage of outstanding balances delinquent at end-Q3. Flow = annualized new 90+ day delinquencies",
        "among previously nonseriously-delinquent balances; not percent of borrowers. Student reporting break 2020–24;",
        "resumed reporting in 2025. Student flow is not comparable across that break."])
    f.line(0,"All debt: any-stage delinquency stock versus serious-delinquency flow",ny,[g("ny_delinquent_stock","Any delinquency (stock)",ny,0),g("ny_total_serious_flow","New 90+ day (flow)",ny,2)],"percent (different denominators)",zero=True,fmt=pct,freq="annual")
    f.line(1,"Flow into 90+ days late by debt type",ny,[g("ny_mortgage_serious_flow","Mortgage",ny,0),g("ny_card_serious_flow","Credit card",ny,2),g("ny_auto_serious_flow","Auto",ny,1),g("ny_student_serious_flow","Student (report break)",ny,3)],"annualized percent",zero=True,fmt=pct,freq="annual")
    f.save(out/"08_delinquency.svg")

    f=Figure("Required debt payments and bank loan performance","U.S. quarterly Q1 2019–Q3 2026, seasonally adjusted",[
        "Source: Federal Reserve Board Household Debt Service Ratios (TDSP, MDSP, CDSP; Dec 16, 2026) and bank loan",
        "delinquency rates (DRCCLACBS, DRCLACBS, DRSFRMACBS; Dec 1, 2026) via FRED.",
        "DSR = required aggregate debt payments / DPI; new methodology from Q2 2024 release with historical back series.",
        "Bank delinquency = loans 30+ days past due or nonaccrual / balances; commercial banks only, not NY Fed CCP.",
        cutoff])
    f.line(0,"Required debt service relative to personal disposable income",q,[g("TDSP","Total",q,0),g("MDSP","Mortgage",q,1),g("CDSP","Consumer",q,2)],"percent of DPI",zero=True,fmt=pct,freq="quarterly")
    f.line(1,"Commercial-bank loans: delinquency ratios",q,[g("DRCCLACBS","Credit cards",q,0),g("DRCLACBS","Consumer loans",q,1),g("DRSFRMACBS","Single-family mortgages",q,2)],"percent of balances",zero=True,fmt=pct,freq="quarterly")
    f.save(out/"09_debt_service_banks.svg")

    f=Figure("Household resilience: self-reported financial buffers","U.S. Federal Reserve SHED (2019–2025) and SCF (2013–2025)",[
        "Source: Federal Reserve Economic Well-Being of U.S. Households in 2025, Figs. 1, 22, 24, 26 (May 13, 2026);",
        "SCF 2025 report, Table 5 (Oct 9, 2026). SHED is adult self-report; financial comfort and cash responses all adults.",
        "$400 cash equivalent includes credit card paid in full next statement; would pay, not necessarily could pay.",
        "SCF high payment burden is percentage of families; distinguish from aggregate required payments / DPI."])
    f.line(0,"Financial security and emergency / health expenses",a,[g("shed_okay","Okay or comfortable",a,0),g("shed_cash400","Would pay $400 in cash",a,1),g("shed_skip_medical","Skipped medical care",a,2),g("shed_retirement","Retirement on track*",a,3)],"percent (*nonretired adults)",zero=True,fmt=pct,freq="annual")
    f.bar(1,"SCF: families with debt payments greater than 40% of income",[(str(y),panel["scf_high_dsr"][f"{y}-01-01"],COLORS[2 if y==2025 else 0]) for y in (2013,2016,2019,2022,2025)],"percent of families",fmt=pct)
    f.save(out/"10_resilience.svg")

    f=Figure("Consumer budgets: actual spending by income group","BLS Consumer Expenditure Surveys (CE), calendar years 2019–2025 • nominal dollars per consumer unit",[
        "Source: BLS CE Table A releases Sep 8, 2022 and Dec 19, 2025; Table 1 and Table 3, Oct 29, 2026 (USDL-26-1619).",
        "Mean estimates, not medians or matched households. 2025 geographic sample changed; Oct/Nov not collected;",
        "BLS adjusted weights. Housing includes rent and owned dwelling expenses; not house prices or rent for renter only.",
        "Pretax income differs from spendable income. Expenditures need not equal reported income; differences are not saving.",
        "Quintiles are sorted by reported pretax income within each quarter; composition and financing vary by quintile."],panels=3)
    f.line(0,"Average pretax income and annual spending",a,[g("ce_income","Pretax income",a,0,.001),g("ce_spending","Total expenditure",a,2,.001)],"thousand USD/year",zero=True,fmt=lambda v:f"${v:.1f}k",freq="annual")
    f.line(1,"Selected components of average expenditure",a,[g("ce_housing","Housing",a,0,.001),g("ce_transport","Transportation",a,1,.001),g("ce_food","Food",a,2,.001),g("ce_health","Healthcare",a,3,.001)],"thousand USD/year",zero=True,fmt=lambda v:f"${v:.1f}k",freq="annual")
    f.bar(2,"2025 mean income and expenditure by income quintile",[(f"Q{n} {kind}",panel[f"ce_q{n}_{code}"]["2025-01-01"]/1000,COLORS[0 if code=="income" else 2]) for n in range(1,6) for code,kind in [("income","income before taxes"),("spending","expenditure")]],"thousand USD/year",fmt=lambda v:f"${v:.1f}k")
    f.save(out/"11_consumer_budgets.svg")
