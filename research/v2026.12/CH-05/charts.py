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


def draw_charts(out,panel,monthly,quarterly,affordability):
    md={r["period_start"]:r for r in monthly};qd={r["period_start"]:r for r in quarterly}
    m=sorted(p for p in md if p>="2019-01-01")
    q=sorted(p for p in qd if p>="2019-01-01")
    a=[f"{y}-01-01" for y in range(2019,2027)]
    nov=[f"{y}-11-01" for y in range(2019,2027)]
    def g(s,label,dates,color=0,scale=1):
        return label,[panel[s].get(p)*scale if panel[s].get(p) is not None else None for p in dates],COLORS[color]
    def d(s,label,dates,source,color=0,scale=1):
        return label,[float(source[p][s])*scale if source[p][s] else None for p in dates],COLORS[color]
    def idx(s,label,dates,color=0,base="2019-11-01"):
        return g(s,label,dates,color,100/panel[s][base])
    def aff(k,label,color=0):
        return label,[float(r[k]) if r[k] else None for r in affordability],COLORS[color]
    pct=lambda x:f"{x:.1f}%";usd=lambda x:f"${x:,.0f}";num=lambda x:f"{x:.2f}"
    cutoff="Data available by December 26, 2026 (Pacific); latest observations may be revised."
    f=Figure("Home prices: cumulative gains and recent pace","U.S. monthly, Jan 2019–Nov 2026; FHFA purchase-only HPI through Sep, CPI through Nov (SA)",[
        "Sources: FHFA, Nov 24, 2026 via FRED HPIPONM226S; BLS CPI-U CPIAUCSL (Dec 10 vintage).",
        "Real proxy = FHFA index divided by all-items CPI-U, then rebased; October 2025 CPI unavailable (gap retained).",
        "Price index tracks repeat transactions, not median prices or monthly ownership costs.",
        cutoff])
    f.line(0,"Home prices remain far above pre-pandemic levels",m,[d("house_purchase_index_2019sep100","Nominal HPI",m,md,0),d("house_purchase_real_index_2019sep100","CPI-adjusted HPI",m,md,1)],"Index, Sep 2019 = 100")
    f.line(1,"Year-over-year price appreciation",m,[d("purchase_hpi_yoy_pct","Purchase-only HPI",m,md,0),d("cpi_yoy_pct","All-items CPI-U",m,md,2)],"percent",zero=True,fmt=pct)
    f.save(out/"01_home_prices.svg")

    f=Figure("Housing markets have diverged geographically","FHFA all-transactions repeat-transaction indexes, Q1 2019–Q3 2026 (NSA)",[
        "Source: FHFA Nov 24, 2026 via FRED USSTHPI, CASTHPI, TXSTHPI, NYSTHPI, FLSTHPI, WASTHPI, AZSTHPI, NVSTHPI,",
        "ATNHPIUS41940Q (San Jose-Sunnyvale-Santa Clara), ATNHPIUS12420Q (Austin-Round Rock-Georgetown).",
        "All-transactions includes refinancing appraisals, unlike national purchase-only HPI; equal base, not price levels.",
        cutoff],3)
    f.line(0,"Selected states: cumulative price change",q,[d(s.lower()+"_index_2019q3100",label,q,qd,i) for i,(s,label) in enumerate([("USSTHPI","United States"),("CASTHPI","California"),("TXSTHPI","Texas"),("NYSTHPI","New York"),("FLSTHPI","Florida")])],"Index, Q3 2019 = 100",freq="quarterly")
    f.line(1,"Selected tech metros: cumulative price change",q,[d(s.lower()+"_index_2019q3100",label,q,qd,i) for i,(s,label) in enumerate([("USSTHPI","United States"),("ATNHPIUS41940Q","San Jose MSA"),("ATNHPIUS12420Q","Austin MSA")])],"Index, Q3 2019 = 100",freq="quarterly")
    states=[("New York","NYSTHPI"),("United States","USSTHPI"),("Texas","TXSTHPI"),("Florida","FLSTHPI"),("Arizona","AZSTHPI"),("California","CASTHPI"),("Washington","WASTHPI"),("San Jose MSA","ATNHPIUS41940Q"),("Austin MSA","ATNHPIUS12420Q"),("Nevada","NVSTHPI")]
    f.bar(2,"Latest year-over-year change (Q3 2026 vs Q3 2025)",[(label,float(qd[q[-1]][s.lower()+"_yoy_pct"]),COLORS[0] if float(qd[q[-1]][s.lower()+"_yoy_pct"])>=0 else COLORS[2]) for label,s in states],"percent",lambda x:f"{x:+.1f}%",lim=(-10,8))
    f.save(out/"02_regional_prices.svg")

    f=Figure("Mortgage financing: buying a home costs more","U.S., last weekly Freddie Mac 30-year fixed mortgage quote each November, 2019–2026",[
        "Sources: Freddie Mac PMMS annual archives (selected rates); Census/HUD MSPNHSUS; BEA A229RC0; Census CPS MEHOINUSA646N.",
        "Illustrative monthly principal + interest, 30 years, 20% down, no taxes, insurance, HOA, closing costs or points.",
        "Median new sale price is composition-sensitive. DPI per person is a mean after tax, not median household income.",
        "PMMS methodology changed Nov 2022; weekly rates are not monthly averages. 2026 household income not yet observed.",
        cutoff],3)
    f.line(0,"Quoted mortgage rate, last November week",a,[aff("rate_percent","30-year fixed",0)],"percent",zero=True,fmt=lambda x:f"{x:.2f}%",freq="annual")
    f.line(1,"Illustrative monthly principal and interest",a,[aff("fixed_400k_payment_usd","Fixed $400k home",1),aff("new_median_payment_usd","Median new-home sale",2)],"nominal USD/month",zero=True,fmt=usd,freq="annual")
    f.line(2,"Payment growth versus income growth",a,[aff("pi_index_2019","Median new-home P&I",2),aff("nominal_dpi_person_index_2019","Nominal DPI per person",0)],"Index, Nov 2019 = 100",freq="annual")
    f.save(out/"03_mortgage_affordability.svg")

    f=Figure("Rent, shelter and household utility prices","U.S. CPI-U, Jan 2019–Nov 2026, seasonally adjusted",[
        "Source: BLS Dec 10, 2026 via FRED CUSR0000SEHA, CUSR0000SEHC, CUSR0000SAH1, CUSR0000SEHF01/02, CPIAUCSL.",
        "Rent index = occupied primary residences; owners’ equivalent rent imputes owner housing services, not mortgage payments.",
        "Electricity and piped gas are consumer price indexes, not bills or usage. October 2025 missing; no interpolation.",
        cutoff],3)
    f.line(0,"Cumulative change in occupied-unit housing costs",m,[idx("CUSR0000SEHA","Rent of primary residence",m,0),idx("CUSR0000SEHC","Owners’ equivalent rent",m,1),idx("CUSR0000SAH1","Shelter CPI",m,3),idx("CPIAUCSL","All-items CPI",m,2)],"Index, Nov 2019 = 100")
    f.line(1,"Inflation rate: rent growth versus general prices",m,[d("rent_yoy_pct","Occupied rent CPI",m,md,0),d("oer_yoy_pct","Owners’ equivalent rent",m,md,1),d("cpi_yoy_pct","All-items CPI",m,md,2)],"year-over-year percent",zero=True,fmt=pct)
    f.line(2,"Utility prices relative to general price level",m,[idx("CUSR0000SEHF01","Electricity",m,0),idx("CUSR0000SEHF02","Piped natural gas",m,1),idx("CPIAUCSL","All-items CPI",m,2)],"Index, Nov 2019 = 100")
    f.save(out/"04_rent_and_utilities.svg")
    f=Figure("Asking rents and rental concessions","Zillow listing-market snapshot • November 2026 (not occupied-unit CPI)",[
        "Source: Zillow Research, Dec 14, 2026 rental report; selected published facts, not full Zillow data.",
        "ZORI asking rent is a listing-based typical rent, not ACS gross rent or CPI occupied rent; concessions are not effective rent.",
        "Regions use publisher metro definitions; may differ from FHFA MSA. BLS new-tenant research series paused in April 2026.",
        cutoff],2)
    f.bar(0,"Asking-rent change, November 2026 versus November 2025",[(label,panel[s]["2026-11-01"],COLORS[i]) for i,(s,label) in enumerate([("zori_yoy","United States"),("zori_sj_yoy","San Jose metro"),("zori_austin_yoy","Austin metro")])],"percent",pct,lim=(0,11))
    f.bar(1,"Share of U.S. Zillow listings with concessions",[(p[:4],panel["zillow_concessions"][p],COLORS[i]) for i,p in enumerate(("2025-11-01","2026-11-01"))],"percent of listings",pct,lim=(0,50))
    f.save(out/"04b_asking_rents.svg")


    a24="2024-01-01"
    denom=panel["acs_rent_total"][a24]-panel["acs_rent_not_computed"][a24]
    burden=sum(panel[s][a24] for s in ("acs_rent_30_34","acs_rent_35_39","acs_rent_40_49","acs_rent_50plus"))/denom*100
    severe=panel["acs_rent_50plus"][a24]/denom*100
    f=Figure("Household shelter bills by tenure","U.S. Census ACS 1-year survey, nominal monthly costs, selected survey years",[
        "Source: Census ACS B25064 (gross rent), B25088 (selected owner costs), B25070 (rent/income distribution).",
        "Gross rent includes applicable utilities; owner costs include mortgage where applicable, taxes, insurance, utilities and fees.",
        "Different renter and owner populations; 2020 standard ACS 1-year estimates not released. 2025 distribution not verified.",
        f"2024 rent burden: among renters with computable ratio, {burden:.1f}% spent ≥30% and {severe:.1f}% spent ≥50% of income.",
        cutoff])
    rent=[(str(y),panel["acs_rent"][f"{y}-01-01"],COLORS[0]) for y in [2019,2021,2022,2023,2024,2025]]
    f.bar(0,"Median gross rent by calendar year",rent,"nominal USD/month",usd,lim=(0,2000))
    f.bar(1,"Selected owner costs versus rent, 2025",[(label,panel[s]["2025-01-01"],COLORS[i]) for i,(s,label) in enumerate([("acs_rent","Renter gross rent"),("acs_owner_mortgage","Owner with mortgage"),("acs_owner_no_mortgage","Owner without mortgage")])],"nominal USD/month",usd,lim=(0,2600))
    f.save(out/"05_actual_shelter_costs.svg")

    f=Figure("Housing supply pipeline is slowing","U.S. privately owned residential construction; monthly Jan 2019–Nov 2026 (SAAR except stock)",[
        "Source: Census/HUD New Residential Construction via FRED PERMIT, HOUST, COMPUTSA, UNDCONTSA; releases Dec 17/23.",
        "SAAR = seasonally adjusted annual rate, not units actually built that month. Trailing means smooth sampling volatility.",
        "Nov permits revised Dec 23 from 1.191m to 1.214m; latest starts/completions preliminary with sampling error.",
        cutoff],3)
    f.line(0,"Monthly permits, starts and completions",m,[g("PERMIT","Permits",m,0,.001),g("HOUST","Starts",m,1,.001),g("COMPUTSA","Completions",m,2,.001)],"million units/year (SAAR)",zero=True,fmt=num)
    f.line(1,"Trailing 12-month average of monthly annual rates",m,[d("permit_12m_mean_saar","Permits",m,md,0,.001),d("houst_12m_mean_saar","Starts",m,md,1,.001),d("computsa_12m_mean_saar","Completions",m,md,2,.001)],"million units/year",zero=True,fmt=num)
    f.line(2,"Units currently under construction",m,[g("UNDCONTSA","Under construction",m,3,.001)],"million units (SA stock)",zero=True,fmt=num)
    f.save(out/"06_residential_pipeline.svg")

    f=Figure("Single-family and multifamily cycles","U.S. privately owned construction; trailing 12-month means of monthly SAAR, Jan 2019–Nov 2026",[
        "Source: Census/HUD via FRED HOUST1F, HOUST5F, COMPU1USA, COMPU5MUSA; Dec 17, 2026 release.",
        "5+ units = units in buildings of at least five units; excludes two-to-four-unit buildings, not all rental housing.",
        "Completions lag starts; differences are not exact changes in total stock (demolition, conversion and other effects).",
        cutoff])
    f.line(0,"Single-family starts and completions",m,[d("houst1f_12m_mean_saar","Starts",m,md,0,.001),d("compu1usa_12m_mean_saar","Completions",m,md,2,.001)],"million units/year",zero=True,fmt=num)
    f.line(1,"Units in buildings of five or more: starts and completions",m,[d("houst5f_12m_mean_saar","Starts",m,md,0,.001),d("compu5musa_12m_mean_saar","Completions",m,md,2,.001)],"million units/year",zero=True,fmt=num)
    f.save(out/"07_single_multi.svg")

    f=Figure("Homes are selling more slowly as supply accumulates","U.S. new one-family home sales (monthly) and existing-home matched November anchors",[
        "New: Census/HUD Dec 23 release (HSN1F, HNFSEPUSSA, MSACSR); existing: NAR Nov 2024–26 selected published facts.",
        "New sales = contracts/ deposits, existing = closings, all existing housing types. Inventory: new SA, existing NSA.",
        "Months supply is inventory relative to current sales pace, not months until any individual home sells; scopes differ.",
        cutoff],4)
    f.line(0,"New one-family sales and trailing mean",m,[g("HSN1F","New sales",m,0,.001),d("hsn1f_12m_mean_saar","12-month mean",m,md,1,.001)],"million sales/year (SAAR)",zero=True,fmt=num)
    f.line(1,"New homes: months of supply",m,[g("MSACSR","New months supply",m,2)],"months (SA)",zero=True,fmt=lambda x:f"{x:.1f}")
    last3=a[-3:];yn=nov[-3:]
    f.line(2,"Existing-home sales at matched November anchors",last3,[g("existing_sales","Existing sales",yn,0,1e-6),g("HSN1F","New sales",yn,1,.001)],"million sales/year (SAAR)",zero=True,fmt=num,freq="annual")
    f.line(3,"Months of unsold supply at matched November anchors",last3,[g("existing_supply","Existing supply",yn,0),g("MSACSR","New supply",yn,1)],"months",zero=True,fmt=lambda x:f"{x:.1f}",freq="annual")
    f.save(out/"08_sales_inventory.svg")

    f=Figure("Housing stock, occupancy and vacancy","U.S. Census Housing Vacancy Survey, Q1 2019–Q3 2026, not seasonally adjusted",[
        "Source: Census HVS Oct 28 via FRED ETOTALUSQ176N, EOWNOCCUSQ176N, ERNTOCCUSQ176N,",
        "RRVRUSQ156N, RHVRUSQ156N, RHORUSQ156N.",
        "Rental and homeowner vacancy denominators differ; neither is the share of all homes vacant. Housing stock includes vacant units.",
        "Survey pandemic collection disruption; quarter-to-quarter movement may be sampling noise. Rate changes are percentage points.",
        cutoff],3)
    f.line(0,"Housing inventory by occupancy",q,[g("ETOTALUSQ176N","All units",q,0,.001),g("EOWNOCCUSQ176N","Owner occupied",q,1,.001),g("ERNTOCCUSQ176N","Renter occupied",q,2,.001)],"million housing units",zero=True,fmt=lambda x:f"{x:.1f}",freq="quarterly")
    f.line(1,"Rental and homeowner vacancy rates",q,[g("RRVRUSQ156N","Rental vacancy",q,2),g("RHVRUSQ156N","Homeowner vacancy",q,1)],"percent",zero=True,fmt=pct,freq="quarterly")
    f.line(2,"Homeownership rate",q,[g("RHORUSQ156N","Homeownership",q,0)],"percent of occupied units",fmt=pct,freq="quarterly")
    f.save(out/"09_stock_vacancy.svg")

    f=Figure("Commercial real estate: real prices and cap rates","U.S. selected matched annual anchors, 2019 and 2022–2026",[
        "Source: Federal Reserve November 2026 Financial Stability Report Fig 1.13/1.14 (MSCI RCA; selected rounded facts).",
        "CRE transaction prices deflated using consumer prices. Cap rate = income / property price, volume-weighted across",
        "office, retail, multifamily and industrial sectors; Aug 2026 is estimated. Aggregate can mask property-type divergence.",
        cutoff],2)
    years=(2019,2022,2023,2024,2025,2026)
    f.bar(0,"Inflation-adjusted CRE transaction prices, September",[(str(y),panel["cre_real_price"][f"{y}-09-01"],COLORS[0]) for y in years],"Index, Jan 2001=100",lambda x:f"{x:.1f}",lim=(0,160))
    f.bar(1,"CRE capitalization rates, August",[(str(y),panel["cre_cap_rate"][f"{y}-08-01"],COLORS[1]) for y in years],"percent",lambda x:f"{x:.2f}%",lim=(0,8))
    f.save(out/"10_commercial_real_estate.svg")

    f=Figure("Commercial real estate: bank exposure and stress","U.S. commercial banks, monthly and quarterly 2019–2026",[
        "Source: Federal Reserve H.8 and Charge-Off/Delinquency releases via FRED CREACBM027NBOG, DRCRELEXFACBS, DRSFRMACBS.",
        "CRE balance and delinquency universes differ; bank delinquency = 30+ days past due or nonaccrual, excluding nonbanks.",
        "Aggregates can mask property types and individual banks; no inference of system-wide losses from these rates.",
        cutoff],2)
    f.line(0,"CRE bank loan balances",m,[g("CREACBM027NBOG","CRE loans",m,1,.001)],"nominal USD trillion (NSA)",zero=True,fmt=lambda x:f"${x:.2f}tn")
    f.line(1,"Delinquency share of commercial bank loan balances",q,[g("DRCRELEXFACBS","CRE excl. farmland",q,2),g("DRSFRMACBS","Single-family mortgage",q,1)],"percent (SA)",zero=True,fmt=lambda x:f"{x:.2f}%",freq="quarterly")
    f.save(out/"11_cre_bank_exposure.svg")

    f=Figure("Construction spending is not the same as property demand","U.S. value put in place, monthly Jan 2019–Oct 2026 • nominal SAAR",[
        "Source: Census Value of Construction Put in Place via FRED TLRESCONS, TLOFCONS, TLCOMCONS (Dec 1, 2026).",
        "Office includes data centers and financial buildings; commercial category is retail/wholesale and selected services.",
        "These spending flows are not CRE transaction values, office occupancy, floor area or hyperscaler equipment CapEx.",
        cutoff])
    f.line(0,"Total residential construction spending",m,[g("TLRESCONS","Residential",m,0,.001)],"USD billion/year",zero=True,fmt=lambda x:f"${x:,.0f}bn")
    f.line(1,"Office (including data centers) and commercial categories",m,[g("TLOFCONS","Office incl. data centers",m,1,.001),g("TLCOMCONS","Commercial category",m,2,.001)],"USD billion/year",zero=True,fmt=lambda x:f"${x:,.0f}bn")
    f.save(out/"12_construction_spending.svg")
