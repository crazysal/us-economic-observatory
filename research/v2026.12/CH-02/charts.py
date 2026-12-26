"""Small dependency-free vector charts; each contains its own reading context."""
from html import escape

INK, MUTED, GRID = "#172b3a", "#415b6a", "#dce4e8"
TEAL, BLUE, ORANGE, PURPLE, GRAY = "#007c83", "#315a9c", "#ba6027", "#76549b", "#82919a"

class Figure:
    def __init__(self, path, title, subtitle, height):
        self.path=path
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}">',
                  f'<rect width="1000" height="{height}" fill="white"/>','<g font-family="Arial, sans-serif">']
        self.text(32,36,title,25,bold=True)
        self.text(32,61,subtitle,14,color=MUTED)
    def text(self,x,y,value,size=13,color=INK,bold=False,anchor="start"):
        self.svg.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(value))}</text>')
    def line(self,x1,y1,x2,y2,color=GRID,width=1,dash=False):
        self.svg.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{width}"'+(' stroke-dasharray="5 4"' if dash else '')+'/>')
    def rect(self,x,y,w,h,color):
        self.svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{max(0,h):.2f}" fill="{color}"/>')
    def circle(self,x,y,c):
        self.svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.5" fill="{c}" stroke="white" stroke-width="1"/>')
    def legend(self,x,y,items):
        for label,c in items:
            self.rect(x,y-11,15,11,c);self.text(x+22,y,label,13)
            x+=max(115,24+len(label)*7.2)
    def footer(self,y,*lines):
        self.line(32,y-17,968,y-17)
        for i,l in enumerate(lines):self.text(32,y+i*18,l,12,color=MUTED)
    def save(self):
        self.path.write_text("\n".join(self.svg+["</g></svg>"])+"\n")
    def panel(self,title,unit,top,bottom,labels,ticks,left=84,right=850):
        self.text(32,top-29,title,17,bold=True);self.text(32,top-10,unit,12,color=MUTED)
        def yy(v):return bottom-(v-ticks[0])/(ticks[-1]-ticks[0])*(bottom-top)
        def xx(i):return left+(i+.5)*(right-left)/len(labels)
        for v in ticks:
            self.line(left,yy(v),right,yy(v),GRAY if v==0 else GRID,1.3 if v==0 else 1)
            self.text(left-9,yy(v)+4,f"{v:g}",12,anchor="end",color=MUTED)
        for i,lab in enumerate(labels):self.text(xx(i),bottom+20,lab,12,anchor="middle")
        return xx,yy,(right-left)/len(labels)
    def lines(self,xx,yy,series,fmt):
        for values,lab,c in series:
            prev=None
            for i,v in enumerate(values):
                if v is None:prev=None;continue
                p=(xx(i),yy(v))
                if prev:self.line(*prev,*p,c,2.8)
                self.circle(*p,c);prev=p
            i=max(i for i,v in enumerate(values) if v is not None); v=values[i]
            self.text(xx(i)+12,yy(v)+4,lab+" "+fmt(v),12,color=c,bold=True)
    def grouped(self,xx,yy,step,series,fmt,mark_all=True):
        n=len(series);w=min(32,step/(n+1.0))
        for j,(values,_,c) in enumerate(series):
            for i,v in enumerate(values):
                if v is None:continue
                x=xx(i)+(j-(n-1)/2)*w
                self.rect(x-w/2+1,min(yy(v),yy(0)),w-2,abs(yy(v)-yy(0)),c)
                if mark_all or i==len(values)-1:
                    self.text(x,yy(v)+(-6 if v>=0 else 16),fmt(v),11,color=c,anchor="middle",bold=True)

def draw_charts(out,p):
    def vec(s,ys,div=1):
        return [p[s].get(str(y))/div if str(y) in p[s] else None for y in ys]
    def pct(a,b):return 100*(a/b-1)
    # Census components and age structure deliberately use separate vintage labels.
    f=Figure(out/"population.svg","U.S. population growth slowed to 0.15% in 2026",
             "National resident population • 342.3 million on July 1, 2026 • +507,881 over the preceding year",850)
    years=list(range(2021,2027));x,y,w=f.panel("What changed population?","Millions of people, July 1 prior year–June 30 indicated year",118,355,list(map(str,years)),[-.5,0,.5,1,1.5,2,2.5,3],right=943)
    f.grouped(x,y,w,[(vec("natural_change_m",years),"",ORANGE),(vec("net_migration_m",years),"",TEAL)],lambda v:f"{v:.2f}")
    f.legend(236,392,[("Births minus deaths",ORANGE),("Net international migration",TEAL)])
    f.text(32,420,"Exact latest counts: +536,225 natural increase, −28,344 net international migration.",14,bold=True)
    f.text(32,442,"Migration includes both U.S.-born and foreign-born people. Earlier values shown as published, rounded to 0.01M.",12,color=MUTED)
    age=[("Under 18","u18"),("18–24","18_24"),("25–44","25_44"),("45–64","45_64"),("65+","65plus")]
    f.text(32,480,"Age structure: older population is growing fastest",17,bold=True)
    f.text(32,501,"Change in resident population by age group, April 1 2020 to July 1 2025 (Vintage 2025)",12,color=MUTED)
    zero=347;scale=31
    for i,(lab,k) in enumerate(age):
        prev=p["age_"+k]["2020-04-01"];current=p["age_"+k]["2025-07-01"];v=pct(current,prev); yy=529+i*42
        f.text(32,yy+17,lab,14,bold=True)
        f.text(116,yy+17,f"{prev/1e6:.1f} → {current/1e6:.1f}M",13,color=MUTED)
        bar=scale*v; c=TEAL if v>=0 else ORANGE
        f.rect(min(zero,zero+bar),yy,abs(bar),22,c)
        f.text(zero+bar+(8 if v>=0 else -8),yy+16,f"{v:+.1f}%",13,color=c,bold=True,anchor="start" if v>=0 else "end")
    f.line(zero,526,zero,720,GRAY,1.1)
    f.footer(766,"Sources: U.S. Census Bureau, Vintage 2026 population estimates (Dec 17, 2026); Vintage 2025 age table (Jun 25, 2026).",
             "Age comparison uses a single earlier vintage; do not combine its totals with Vintage 2026. No forecasts shown.",
             "US Economic Observatory • v2026.12 • data cutoff Dec 26, 2026")
    f.save()
    f=Figure(out/"births_deaths.svg","Births remain below 2019 while deaths remain above it",
             "United States • Final registered births and resident deaths • calendar years 2010–2025",630)
    years=list(range(2010,2026));x,y,w=f.panel("Annual vital events","Millions of births or deaths per calendar year",120,365,list(map(str,years)),[0,1,2,3,4,5],right=816)
    f.lines(x,y,[(vec("births",years,1e6),"Births",TEAL),(vec("deaths",years,1e6),"Deaths",ORANGE)],lambda v:f"{v:.2f}M")
    f.text(32,412,"General fertility rate (births per 1,000 females ages 15–44)",17,bold=True)
    f.text(32,443,"2019",13,color=MUTED);f.text(32,470,"58.3",25,bold=True)
    f.text(245,443,"2022",13,color=MUTED);f.text(245,470,"56.0",25,bold=True)
    f.text(458,443,"2025",13,color=MUTED);f.text(458,470,"53.2",25,bold=True)
    f.text(680,443,"2025 births − deaths",13,color=MUTED);f.text(680,470,f"{(p['births']['2025']-p['deaths']['2025']):,}",25,bold=True)
    f.footer(540,"Source: CDC/NCHS, NVSR 74(11) (Aug 2025), Data Briefs 442, 507, 571 (Oct 2026) and 581 (Dec 2026).",
             "Calendar-year register counts differ from Census model-based July–June components; fertility rate is not lifetime births per woman.",
             "US Economic Observatory • v2026.12 • cutoff Dec 26, 2026")
    f.save()
    f=Figure(out/"students.svg","New international enrollment falls as OPT remains elevated",
             "U.S. higher education • Open Doors annual survey, academic years 2018/19–2025/26 • persons, not visa issuances",925)
    years=list(range(2019,2027));labels=[f"{str(y-1)[2:]}/{str(y)[2:]}" for y in years]
    x,y,w=f.panel("Total vs enrolled excluding Optional Practical Training (OPT)","Thousands of international students, including continuing students",119,303,labels,[0,300,600,900,1200],right=784)
    total=vec("od_total",years,1000);opt=vec("od_opt",years,1000);active=[a-b for a,b in zip(total,opt)]
    f.lines(x,y,[(total,"Total",BLUE),(active,"Enrolled ex-OPT",TEAL)],lambda v:f"{v:,.0f}k")
    f.text(32,343,"AY25/26: total −2.7% YoY; enrolled excluding OPT −8.3%. OPT is training participation, not a payroll count.",13,bold=True)
    x,y,w=f.panel("New enrollment vs OPT participation","Thousands of people; new enrollment is a subset of annual total, not F-1 border arrivals",401,591,labels,[0,100,200,300,400],right=784)
    f.lines(x,y,[(vec("od_new",years,1000),"New",BLUE),(opt,"OPT",ORANGE)],lambda v:f"{v:,.0f}k")
    f.text(32,629,"AY25/26: new −17.7% YoY; OPT +14.1%. Graduate enrollment −13.4% (master’s −22%; doctoral +3%).",13,bold=True)
    f.text(32,665,"Fall 2026 survey: year-over-year change reported by responding institutions",17,bold=True)
    f.text(32,685,"Separate preliminary sample of 809 institutions; not a full AY2026/27 national count.",12,color=MUTED)
    for i,(lab,key) in enumerate([("New","new"),("Graduate","grad"),("Total","total"),("OPT","opt"),("Undergrad","ug")]):
        v=p["fall_"+key]["2026-11-16"];xx=34+i*190
        f.text(xx,715,lab,13,color=MUTED);f.rect(xx,727,abs(v)*9,13,ORANGE);f.text(xx,763,f"{v:+g}%",23,color=ORANGE,bold=True)
    f.footer(830,"Source: IIE Open Doors 2026 Fast Facts and annual release (Nov 16, 2026); historical Fast Facts, 2019–2021;",
             "IIE Fall 2026 Snapshot (Nov 2026). AY2020/21–2022/23 included students online from abroad; coverage then changed.",
             "Fall changes are not extrapolated or multiplied into annual totals. US Economic Observatory • v2026.12 • cutoff Dec 26, 2026")
    f.save()
    f=Figure(out/"visas_registration.svg","Visa issuance and H-1B cap demand are different signals",
             "United States • consular visa counts and cap registrations • fiscal-year labels; not matched people or conversion rates",785)
    years=list(range(2020,2025))
    x,y,w=f.panel("Nonimmigrant visa issuance worldwide","Thousands of visas issued during fiscal year (Oct–Sep)",120,320,[f"FY{str(z)[2:]}" for z in years],[0,100,200,300,400,500],right=829)
    f.lines(x,y,[(vec("visa_f1",years,1000),"F-1",TEAL),(vec("visa_j1",years,1000),"J-1",BLUE),(vec("visa_h1b",years,1000),"H-1B",ORANGE)],lambda v:f"{v:.0f}k")
    f.text(32,361,"FY2025–26 annual class totals not verified; FY2024 is the latest plotted. Issuances ≠ entries or status changes.",13,bold=True)
    years=list(range(2021,2027))
    x,y,w=f.panel("H-1B cap: eligible registrations by registration multiplicity","Thousands of registrations associated with cap fiscal year, not unique workers",419,638,[f"FY{str(z)[2:]}" for z in years],[0,200,400,600,800],right=945)
    for i,z in enumerate(years):
        a=p["hcap_single"][str(z)]/1000;b=p["hcap_multiple"][str(z)]/1000;xx=x(i)
        f.rect(xx-26,y(a),52,y(0)-y(a),TEAL);f.rect(xx-26,y(a+b),52,y(a)-y(a+b),ORANGE)
        f.text(xx,y(a+b)-7,f"{a+b:.0f}k",12,bold=True,anchor="middle")
    split=(x(3)+x(4))/2;f.line(split,419,split,638,GRAY,1.5,True)
    f.text(split+8,433,"Beneficiary-centric selection starts FY25",12,bold=True)
    f.legend(114,676,[("No other registration",TEAL),("Beneficiary has multiple registrations",ORANGE)])
    f.footer(716,"Sources: U.S. State Department FY2024 Visa Office report, Table XV(B); USCIS electronic registration, FY2021–26 table.",
             "FY25–26 approx. eligible unique beneficiaries: 442k → 339k (−23%). FY27 registration count not published in source checked.",
             "FY24/25 selection methodology changed; do not treat raw registration drop as labor demand. Cutoff Dec 26, 2026 • v2026.12")
    f.save()
    f=Figure(out/"perm_awards.svg","PERM certification throughput rose; education awards also rose",
             "Two different administrative populations • U.S. fiscal-year applications and academic-year awards, not a cohort pipeline",720)
    years=list(range(2023,2027))
    x,y,w=f.panel("Permanent labor certification (PERM)","Thousands of employer applications, FY Oct–Sep",120,330,[f"FY{str(z)[2:]}" for z in years],[0,50,100,150,200],right=950)
    f.grouped(x,y,w,[(vec("perm_received",years,1000),"Received",BLUE),(vec("perm_certified",years,1000),"Certified",TEAL)],lambda v:f"{v:.0f}k")
    f.text(x(1),y(100),"Not verified",13,color=MUTED,anchor="middle")
    f.legend(120,369,[("Applications received",BLUE),("Applications certified",TEAL)])
    f.text(32,397,"FY26: 90,121 applications remaining Sep 30; analyst review averaged 315 days over 90 days to Nov 30.",13,bold=True)
    f.text(32,420,"Certifications may relate to earlier receipts; excludes prevailing-wage and recruitment time. No approval-rate inference.",12,color=MUTED)
    f.text(32,461,"IPEDS awards at Title IV institutions (provisional, includes certificates)",17,bold=True)
    f.text(32,483,"Academic year, awards rather than unique graduates; nonresident = temporary-status category.",12,color=MUTED)
    for i,(lab,k) in enumerate([("All awards","nces_awards"),("U.S. nonresident awards","nces_nonresident")]):
        xx=32+i*478;a=p[k]["2024"];b=p[k]["2025"]
        f.text(xx,514,lab,14,bold=True)
        f.text(xx,542,f"2023/24: {a:,}  →  2024/25: {b:,}",16)
        f.text(xx,575,f"{pct(b,a):+.1f}%",24,color=TEAL,bold=True)
    f.footer(632,"Sources: DOL OFLC FY2023, FY2025 and FY2026 Q4 selected statistics; FLAG processing times (as of Nov 30, 2026).",
             "NCES IPEDS Table 5, AY2023/24 (Fall 2024 provisional) and AY2024/25 (Fall 2025 provisional).",
             "FY2024 PERM exact table unavailable in acquisition; missing is not zero. US Economic Observatory • cutoff Dec 26, 2026.")
    f.save()

    f=Figure(out/"student_origins.svg","India and China account for 52% of international students",
             "U.S. higher education • Open Doors academic years 2018/19–2025/26 • includes students on OPT",790)
    years=list(range(2019,2027));labels=[f"{str(y-1)[2:]}/{str(y)[2:]}" for y in years]
    x,y,w=f.panel("Two largest places of origin","Thousands of international students by place of origin",120,316,labels,[0,100,200,300,400],right=809)
    f.lines(x,y,[(vec("od_india",years,1000),"India",TEAL),(vec("od_china",years,1000),"China",BLUE)],lambda v:f"{v:.0f}k")
    f.text(32,357,"AY25/26: India −6.5% YoY; China −4.3%. Combined 593,893 of 1,146,163 international students.",13,bold=True)
    f.text(32,395,"Selected other origins and fields: 2024/25 → 2025/26",17,bold=True)
    f.text(32,415,"Percent change in international student counts; includes OPT, not counts of newly admitted or employed people.",12,color=MUTED)
    zero=595;scale=18
    for i,(lab,k) in enumerate([("Nepal","nepal"),("Bangladesh","bangladesh"),("Vietnam","vietnam"),("Math & computer science","math_cs"),("Engineering","engineering"),("Business & management","business"),("Health professions","health")]):
        a=p["od_"+k]["2025"];b=p["od_"+k]["2026"];v=pct(b,a);yy=436+i*34
        f.text(32,yy+14,lab,13,bold=True)
        f.text(228,yy+14,f"{a:,} → {b:,}",12,color=MUTED)
        bar=scale*v;c=TEAL if v>=0 else ORANGE
        f.rect(min(zero,zero+bar),yy,abs(bar),18,c)
        f.text(zero+bar+(7 if v>=0 else -7),yy+14,f"{v:+.1f}%",12,color=c,bold=True,anchor="start" if v>=0 else "end")
    f.line(zero,432,zero,672,GRAY)
    f.footer(714,"Source: IIE Open Doors 2026 Fast Facts (Nov 16, 2026), historical Fast Facts 2019–2024. Selected groups, not exhaustive.",
             "AY2020/21–2022/23 include online study from abroad; coverage later changed. Field counts include all academic levels.",
             "US Economic Observatory • v2026.12 • cutoff Dec 26, 2026")
    f.save()
