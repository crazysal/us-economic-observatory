"""Standalone SVG figures; deterministic, editable text, no external assets."""
from html import escape
from math import floor, ceil, log10
from statistics import mean

COLORS=("#137C80","#364A91","#C26727","#99648A","#607284","#2D875C")
NAVY="#172b3a"; GRID="#dce4e8"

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
    def line(self,i,title,dates,groups,unit,zero=False,lim=None,fmt=lambda v:f"{v:.1f}"):
        # groups: (label, values, color). Missing values break lines.
        top=111+i*290;bottom=top+210;x0=75;x1=720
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
            if p.endswith("-01-01"):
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
            self.s += [ln(741,yy-4,761,yy-4,c,3),tx(768,yy,label,13,"bold"),
                       tx(768,yy+15,f"{dates[j][:7]}: {fmt(vs[j])}",12,color=c)]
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

def draw_charts(out,panel,sectors,derived):
    dates=[p for p in sorted(panel["PAYEMS"]) if p>="2019-01-01"]
    dv={r["period_start"]:r for r in derived}
    def group(s,label,transform=lambda x:x,color=0):
        return label,[transform(panel[s][p]) if panel[s].get(p) is not None else None for p in dates],COLORS[color]
    def index(s,label,color=0,base="2019-11-01"):
        return group(s,label,lambda v:100*v/panel[s][base],color)
    def dd(s,label,color=0,transform=lambda v:v):
        return label,[transform(float(dv[p][s])) if dv[p][s] else None for p in dates],COLORS[color]
    def v(s,p):return panel[s][p]
    def delta(s,p,base):return 100*(v(s,p)/v(s,base)-1)
    nov="2026-11-01";prev="2025-11-01";base="2019-11-01"
    src="Source: BLS via FRED; vintage as displayed in December 2026; cutoff Dec 26, 2026 (Pacific)."
    prelim="October and November 2026 CES estimates subject to revision; payroll jobs count jobs, not unique people."
    f=Figure("U.S. payroll jobs: level and momentum","Monthly data, January 2019–November 2026 • seasonally adjusted",[
        src,"FRED PAYEMS, USPRIV, USGOVT. Three-month average = (current payroll level − level 3 months earlier) / 3.",
        prelim,"Momentum panel starts January 2022 to make the post-reopening trajectory legible; full 2010–26 panel retained."])
    f.line(0,"Payroll employment (millions of jobs)",dates,[group("PAYEMS","Total nonfarm",lambda x:x/1000),group("USPRIV","Private",lambda x:x/1000,1)],"millions",fmt=lambda x:f"{x:.2f}m")
    n=next(i for i,p in enumerate(dates) if p=="2022-01-01")
    momentum=[dd("payroll_yoy_thousand","12-month change",0,lambda x:x/1000),dd("payroll_3m_avg_net_thousand","3-month avg / month",2,lambda x:x/1000)]
    f.line(1,"Post-reopening net change, January 2022–November 2026",dates[n:],[(a,vs[n:],c) for a,vs,c in momentum],"million jobs",zero=True,fmt=lambda x:f"{x:+.3f}m")
    f.save(out/"01_payroll_momentum.svg")
    f=Figure("Industry divergence: where payrolls went","November 2026 vs November 2025; multi-year industry levels • U.S. CES, SA",[
        src,"Industry codes: USEHS, USPBS, USCONS, USTPU, MANEMP, USFIRE, USINFO, USLAH, USMINE, USGOVT; CES6054150001.",
        "Bars: nonoverlapping major sectors; residual includes other services and rounding / independent seasonal adjustment.",
        "Computer systems design is a subset of professional services; Information is NAICS 51, not all technology work.",prelim])
    labels={"USEHS":"Private education & health","USPBS":"Professional & business","USCONS":"Construction","USTPU":"Trade, transport & utilities","MANEMP":"Manufacturing","USFIRE":"Financial activities","USINFO":"Information","USLAH":"Leisure & hospitality","USMINE":"Mining & logging","USGOVT":"Government","residual":"Other services / residual"}
    bars=sorted([(labels[r["series_id"]],r["yoy_change_thousand"],COLORS[0] if r["yoy_change_thousand"]>=0 else COLORS[2]) for r in sectors],key=lambda r:-r[1])
    f.bar(0,"Contribution to net payroll change (thousand jobs)",bars,"thousands of jobs",fmt=lambda x:f"{x:+.0f}k")
    f.line(1,"Selected industry payrolls (November 2019 = 100)",dates,[index("USINFO","Information",0),index("CES6054150001","Computer systems design",2),index("USPBS","Professional/business",1),index("USEHS","Education/health",3)],"index",fmt=lambda x:f"{x:.1f}")
    f.save(out/"02_industry_divergence.svg")
    f=Figure("Household labor market: slack and participation","Monthly CPS, January 2019–November 2026 • seasonally adjusted, percent",[
        src,"FRED UNRATE, U6RATE, LNS14000036, CIVPART, EMRATIO, LNS12300060, LNS11300060.",
        "U-6 adds marginal attachment and involuntary part-time to unemployment; ages 20–24 are not recent college graduates.",
        "Participation / employment ratios use civilian noninstitutional population; prime age 25–54. Oct 2025 missing; not interpolated."])
    f.line(0,"Unemployment and broader labor underutilization",dates,[group("UNRATE","U-3 unemployment",color=0),group("U6RATE","U-6 underutilization",color=1),group("LNS14000036","Ages 20–24 unemployment",color=2)],"percent",zero=True,fmt=lambda x:f"{x:.1f}%")
    f.line(1,"Participation and employment-to-population ratios",dates,[group("CIVPART","All 16+ participation",color=0),group("EMRATIO","All 16+ employed",color=1),group("LNS11300060","Prime-age participation",color=2),group("LNS12300060","Prime-age employed",color=3)],"percent",fmt=lambda x:f"{x:.1f}%")
    f.save(out/"03_household_slack.svg")
    f=Figure("Hiring, quits and layoffs: gross flows","Monthly JOLTS, January 2019–October 2026 • national estimates, seasonally adjusted",[
        src,"FRED JTSHIR, JTSQUR, JTSLDR, JTSJOR, JTSJOL, UNEMPLOY. Flows are events, not unique people.",
        "Rates: hires/quits/layoffs as share of employment; openings rate as share of employment plus openings.",
        "Openings per unemployed is JOLTS openings divided by same-month CPS unemployment; Oct 2025 missing.",
        "October 2026 is preliminary. One opening does not imply one hire."])
    f.line(0,"Gross turnover rates",dates,[group("JTSHIR","Hires",color=0),group("JTSQUR","Quits",color=1),group("JTSLDR","Layoffs & discharges",color=2),group("JTSJOR","Openings rate",color=3)],"percent",zero=True,fmt=lambda x:f"{x:.1f}%")
    f.line(1,"Job openings per unemployed person",dates,[dd("openings_per_unemployed","Openings / unemployed",0)],"ratio",zero=True,fmt=lambda x:f"{x:.2f}×")
    f.save(out/"04_turnover.svg")
    f=Figure("Hourly pay vs prices and aggregate wage bill","January 2019–November 2026 • indexes use November 2019 = 100; national SA",[
        src,"FRED CES0500000003, CPIAUCSL, AWHAETP, USPRIV. Real hourly earnings = nominal earnings / CPI-U.",
        "Wage-bill proxy = private payroll jobs × average hourly earnings × average weekly hours; current dollars.",
        "Proxy is not BEA compensation, benefits or payroll tax receipts; average wages are composition-sensitive.",
        "October 2025 CPI missing; real line breaks. Latest CES values preliminary."])
    f.line(0,"Private hourly earnings and all-items CPI-U",dates,[index("CES0500000003","Nominal hourly pay",0),index("CPIAUCSL","Consumer prices",2),dd("real_hourly_2019nov100","Real hourly pay",1)],"index",fmt=lambda x:f"{x:.1f}")
    f.line(1,"Private weekly payroll proxy",dates,[dd("private_nominal_weekly_payroll_proxy_usd_bn","Nominal wage bill",0)],"USD billions/week",fmt=lambda x:f"${x:.1f}bn")
    f.save(out/"05_pay_and_prices.svg")
    f=Figure("Regional payrolls: selected states and tech metros","Matched November observations • percentage change since 2019 and 2022, not population-adjusted",[
        src,"BLS State and Metro Area Employment: CANA, TXNA, FLNA, NYNA, WANA, AZNA, NVNA; SANF806NA, SEAT653NA, AUST448NA, SANJ906NAN.",
        "State and metro payroll jobs by workplace; selected regions, not national decomposition; geography may change with benchmark.",
        "San Jose is NSA, hence matched November only; other series SA. November 2026 preliminary."])
    region=[("CANA","California"),("TXNA","Texas"),("FLNA","Florida"),("NYNA","New York"),("WANA","Washington"),("AZNA","Arizona"),("NVNA","Nevada")]
    metros=[("SANF806NA","San Francisco MSA"),("SANJ906NAN","San Jose MSA (NSA)"),("SEAT653NA","Seattle MSA"),("AUST448NA","Austin MSA")]
    f.bar(0,"Selected states: November 2019 to November 2026",sorted([(name,delta(s,nov,base),COLORS[0]) for s,name in region],key=lambda r:-r[1]),"% change",fmt=lambda x:f"{x:+.1f}%")
    f.bar(1,"Selected metro areas: November 2022 to November 2026",sorted([(name,delta(s,nov,"2022-11-01"),COLORS[0] if delta(s,nov,"2022-11-01")>=0 else COLORS[2]) for s,name in metros],key=lambda r:-r[1]),"% change",fmt=lambda x:f"{x:+.1f}%")
    f.save(out/"06_regional_payrolls.svg")
    f=Figure("Technology occupations: national vs Silicon Valley","May OEWS occupational jobs across all industries; national 2022–2025 and San Jose 2024–2025",[
        "Source: BLS OEWS May 2022 SOC 15-0000, 15-1252, 15-2051; May 2025 national table 1, released May 15, 2026.",
        "San Jose MSA: BLS regional May 2024 (May 1, 2025) and May 2025 (July 9, 2026) releases. Cutoff Dec 26, 2026.",
        "Bars show percent difference between estimated counts, not exact realized job changes; survey panels overlap.",
        "Software developers and data scientists are subsets of computer/math; estimates exclude self-employment.",
        "National and metro intervals differ; no 2026 OEWS observations available."])
    occ=[("computer_math","All computer & mathematical"),("software_dev","Software developers"),("data_scientist","Data scientists")]
    for i,(geo,b,yr) in enumerate([("us","2022-05-01","2022"),("sj","2024-05-01","2024")]):
        bars=[(label,delta(f"oews_{geo}_{s}_jobs","2025-05-01",b),COLORS[0] if delta(f"oews_{geo}_{s}_jobs","2025-05-01",b)>=0 else COLORS[2]) for s,label in occ]
        f.bar(i,f"{'United States' if geo=='us' else 'San Jose MSA'}: May {yr} to May 2025",bars,"% change in estimated jobs",fmt=lambda x:f"{x:+.1f}%",lim=(-15,80))
    f.save(out/"07_occupational_jobs.svg")
    f=Figure("Technology cuts vs the economy-wide announced cuts","Challenger, Gray & Christmas, U.S.-based employers • matched January–November windows",[
        "Source: Challenger November reports 2023, 2025 and 2026 (matched YTD comparisons in each). Cutoff Dec 26, 2026.",
        "Announcements may not become realized layoffs, may cover jobs overseas, and are not a BLS payroll measure.",
        "Technology is Challenger's industry grouping, not NAICS Information or technology occupations. Panel axes use different scales.",
        "Do not add these counts to JOLTS separations or use them as an employment denominator."])
    for i,(s,title) in enumerate([("challenger_tech","Technology industry"),("challenger_total","All industries")]):
        f.bar(i,title,[(str(yr),v(s,f"{yr}-01-01")/1000,COLORS[2] if yr==2026 else COLORS[0]) for yr in range(2022,2027)],
              "thousand announced cuts",fmt=lambda x:f"{x:,.1f}k")
    f.save(out/"08_announced_cuts.svg")

    f=Figure("Information industry: weaker vacancies, higher layoffs","U.S. JOLTS Information industry; trailing 12-month means through October 2026, not seasonally adjusted",[
        src,"FRED JTU5100JOL, JTU5100HIL, JTU5100LDL. Complete 12-month means remove most calendar-seasonality.",
        "Openings = last-business-day stock. Hires and layoffs/discharges = gross monthly events.",
        "October 2026 is preliminary; Information is not all tech occupations; do not add to Challenger announcements."])
    f.line(0,"Open positions and actual hires",dates,[dd("information_12m_mean_openings_thousand","Openings",0),dd("information_12m_mean_hires_thousand","Hires per month",1)],"thousands",zero=True,fmt=lambda x:f"{x:.1f}k")
    f.line(1,"Layoffs and discharges",dates,[dd("information_12m_mean_layoffs_thousand","Layoffs per month",2)],"thousand events/month",zero=True,fmt=lambda x:f"{x:.1f}k")
    f.save(out/"09_information_turnover.svg")
    f=Figure("Covered payroll jobs and wages: county contrasts","QCEW preliminary Q2 2026; June jobs YoY versus Q2 average weekly wage YoY",[
        "Source: BLS County Employment and Wages, Dec 2, 2026, Table 1 (USDL-26-1745); cutoff Dec 26, 2026.",
        "UI-covered employment: workplace jobs in June; weekly wages: per-job quarterly average, nominal USD.",
        "Wages include irregular pay and industry mix; not median household income or typical worker pay.",
        "Selected counties; not metro areas or state totals."])
    local=[("US","United States"),("06085","Santa Clara County, CA"),("53033","King County, WA"),("48453","Travis County, TX")]
    for i,(s,p,title) in enumerate([("jobs_yoy","2026-06-01","June covered employment: year-over-year"),("wage_yoy","2026-04-01","Q2 average weekly wage: year-over-year")]):
        f.bar(i,title,[(name,v(f"qcew_{geo}_{s}",p),COLORS[0] if geo=="US" else COLORS[1]) for geo,name in local],"% change",fmt=lambda x:f"{x:+.1f}%")
    f.save(out/"10_qcew_counties.svg")
