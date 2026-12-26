"""Build CH-04 from the frozen monthly / quarterly panel and selected facts."""
from __future__ import annotations

import argparse
import calendar
import csv
import json
from datetime import date, datetime, time, timezone
from pathlib import Path
from shutil import copyfile
from statistics import mean
from zoneinfo import ZoneInfo
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / "data/processed/v2026.12/CH-04"
sys.path.insert(0, str(ROOT))
from tools.vintage import SCHEMAS, validate_bundle, freeze, verify
from supplemental import records, NYFED, BOG, CENSUS
from charts import draw_charts

RELEASE = "v2026.12"
TASK = "CH-04"
BEA="U.S. Bureau of Economic Analysis"
BLS="U.S. Bureau of Labor Statistics"
RIGHTS={BEA:"https://www.bea.gov/help/faq/145",
        BOG:"https://www.federalreserve.gov/disclaimer.htm",
        CENSUS:"https://www.census.gov/about/policies/citation.html",
        BLS:"https://www.bls.gov/bls/linksite.htm",
        NYFED:"https://www.newyorkfed.org/privacy/termsofuse"}
Q3="2026-07-01"
NOV = "2026-11-01"

def write(path, fields, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields.split(",") if isinstance(fields,str) else fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

def lag(p,n):
    d=date.fromisoformat(p)
    q=d.year*12+d.month-1-n
    return f"{q//12:04d}-{q%12+1:02d}-01"

def end(p,freq):
    d=date.fromisoformat(p)
    m=12 if freq=="annual" else d.month+(2 if freq=="quarterly" else 0)
    return f"{d.year:04d}-{m:02d}-{calendar.monthrange(d.year,m)[1]:02d}"

def fmt(x):
    return "" if x is None else f"{x:.3f}"

def pct(a,b):
    return 100*(a/b-1) if a is not None and b is not None and b>0 else None

def mean_complete(values):
    return mean(values) if values and all(v is not None for v in values) else None

def metadata(code,m):
    title,units,release=m["Title"],m["Units"],m["Release"]
    publisher=m["Source"]
    if code=="POPTHM":
        unit,scale,kind,price="thousand persons",1000,"stock","not applicable"
    elif units.startswith("Billions of Chained"):
        unit,scale,kind,price="chained 2017 USD billion",10**9,"flow_rate","chained 2017 USD"
    elif units=="Chained 2017 Dollars":
        unit,scale,kind,price="chained 2017 USD/person",1,"flow_rate","chained 2017 USD"
    elif units=="Billions of Dollars":
        unit,scale,kind,price="USD billion",10**9,"flow_rate","nominal"
    elif units=="Millions of U.S. Dollars":
        unit,scale,kind,price="USD million",10**6,"stock","nominal"
    elif units=="Dollars":
        unit,scale,kind,price="USD/person",1,"flow_rate","nominal"
    elif units=="2025 C-CPI-U Dollars":
        unit,scale,kind,price="2025 USD",1,"flow","constant 2025 USD (C-CPI-U)"
    elif units=="Current Dollars":
        unit,scale,kind,price="USD",1,"flow","nominal"
    elif units in ("Percent","Percent of Aggregate"):
        unit,scale,kind,price="percent",1,"rate","not applicable"
    elif units=="Ratio":
        unit,scale,kind,price="ratio",1,"rate","not applicable"
    elif units.startswith("Index"):
        unit,scale,kind,price=units,1,"index","not applicable"
    else:
        raise ValueError((code,units))
    adj=m["Seasonal Adjustment"]
    note={
      BEA:"BEA national accounts; personal sector includes nonprofit institutions serving households. Dollar flows in this panel are annual rates, not amounts earned in the observation period.",
      BOG:"Federal Reserve aggregate estimates; as displayed in December 2026, not initial release vintages.",
      CENSUS:"CPS ASEC annual money income estimates; population and survey methods may change; 2025 dollars for real series.",
      BLS:"All-items CPI-U; October 2025 observation unavailable; no interpolation.",
    }[publisher]
    if code=="POPTHM": note="BEA population (thousands of persons); denominator proxy for per-resident stocks, not per household or credit borrower."
    if code=="PCEPI": note="BEA chain-type PCE price index (2017=100); used for approximate price-adjusted stock comparisons."
    if release.startswith("Z.1"):
        note="Z.1 end-quarter levels; households and nonprofit organizations unless household-only explicitly indicated; no annualization of stocks despite publisher adjustment label."
    if code=="HNONWPDPI": note="Published net worth / annualized disposable personal income; combined household and nonprofit sector."
    if release=="Household Debt Service Ratios":
        note="Required debt payments / DPI. New credit-bureau-based methodology released 2024Q2 with historical back series; old DSR not spliced."
    if release.startswith("Charge-Off"):
        note="Commercial-bank delinquent balances / loans outstanding (30+ days past due or nonaccrual); not NY Fed consumer credit panel."
    if release.startswith("Distributional"):
        note="DFA household wealth shares, modeled quarterly; 2025 SCF incorporated Dec 18, 2026; 2022Q3–2025Q3 interpolated, later quarters extrapolated. Top 0.1% is nested in top 1%."
    return dict(concept=title,code=code,frequency=m["Frequency"].split(",")[0].lower(),
                unit=unit,scale=scale,adjustment="NSA" if adj.startswith("Not") else "SAAR" if adj.endswith("Annual Rate") else "SA",
                price=price,geography="US",kind=kind,note=note,publisher=publisher,rights="permitted",
                url=f"https://fred.stlouisfed.org/data/{code}",availability=f"https://fred.stlouisfed.org/data/{code}")

def build(out):
    out.mkdir(parents=True,exist_ok=False)
    bundle=out/"bundle";bundle.mkdir()
    copyfile(ROOT/"config/runs/v2026.12.json",bundle/"run.json")
    meta=json.loads((HERE/"fred_metadata.json").read_text())
    fetched=meta["retrieved_at"]
    retrieved=datetime.fromisoformat(fetched)
    rows=read(DATA/"panel.csv")
    dates=[r["period_start"] for r in rows]
    if dates!=sorted(set(dates)) or any(lag(b,1)!=a for a,b in zip(dates,dates[1:])):
        raise ValueError("monthly panel periods must be unique, consecutive and ordered")
    if set(rows[0])!={"period_start",*meta["fred"]}:
        raise ValueError("panel codes do not match source metadata")
    defs={}; sources={}; observations=[]; resolved=[]; indexed={}; panel={}

    def define(sid, m, entries):
        # entries: start, end, value, release day, availability timestamp, URL, status
        a=min(x[0] for x in entries);b=max(x[1] for x in entries)
        d=dict(series_id=sid,definition_version="1",concept=m["concept"],publisher=m["publisher"],
            series_code=m["code"],frequency=m["frequency"],unit=m["unit"],scale=m["scale"],
            seasonal_adjustment=m["adjustment"],price_basis=m["price"],geography_scope=m["geography"],
            period_type=m["kind"],aggregation_rule="Matched periods; means of flows/rates only, stock levels at end of period",
            revision_policy="Freeze displayed December 2026 vintage; never overwrite; later restatements separate",
            start_date=a,end_date=b,break_note=m["note"])
        defs[sid]=d
        resolved.append(dict(series_id=sid,definition_version="1",source_key=m["publisher"],selector=m["code"],
            geographies=[m["geography"]],redistribution_status=m["rights"],
            vintage_strategy="Displayed FRED last-update or specific publication date; NY Fed matched Q3 release facts as published; SCF/SHED latest report vintage. Preserve selected factual values only.",
            coverage_note=m["note"],definition_evidence_url=m["url"],
            vintage_evidence_url=m["availability"],rights_evidence_url=RIGHTS[m["publisher"]]))
        panel[sid]={}
        for start,finish,value,day,available,url,status in entries:
            source_id=f"src_{sid}_{day}_{status}"
            vintage=f"{day} publication/display vintage"
            if source_id not in sources:
                sources[source_id]=dict(source_id=source_id,release_id=RELEASE,publisher=m["publisher"],
                    title=m["concept"],series_code=m["code"],source_url=url,data_access_url=url,
                    frequency=m["frequency"],unit=m["unit"],scale=m["scale"],geography=m["geography"],
                    seasonal_adjustment=m["adjustment"],price_basis=m["price"],data_vintage=vintage,
                    release_date=day,available_at_utc=available,availability_ref=url,retrieved_at_utc=fetched if sid in meta["fred"] else meta["supplemental_retrieved_at"],
                    source_status=status,redistribution_status=m["rights"],raw_ref=url,
                    notes=m["note"]+(" Publisher metadata " + m["publisher_units"] if "publisher_units" in m else ""))
            oid=f"{sid}.{start}"
            o=dict(observation_id=oid,release_id=RELEASE,series_id=sid,definition_version="1",geography_id=m["geography"],
                period_start=start,period_end=finish,period_type=m["kind"],value=value,unit=m["unit"],scale=m["scale"],
                seasonal_adjustment=m["adjustment"],price_basis=m["price"],status=status,release_date=day,
                vintage=vintage,source_id=source_id,raw_ref=url,
                notes="Publisher did not report October 2025; blank preserved." if status=="unavailable" else "")
            observations.append(o);indexed[sid,start]=o;panel[sid][start]=float(value) if value!="" else None

    for code,m in meta["fred"].items():
        md=metadata(code,m);md["publisher_units"]=m["Units"]
        first,last=m["Date Range"].split(" to ")
        start=max(first,dates[0]);freq=md["frequency"]
        stamp=m["Last Updated"]
        timestamp=datetime.strptime(stamp.rsplit(" ",1)[0],"%Y-%m-%d %I:%M %p").replace(tzinfo=ZoneInfo("America/Chicago"))
        available=timestamp.astimezone(timezone.utc).isoformat()
        day=timestamp.date().isoformat()
        entries=[]
        for r in rows:
            p=r["period_start"];v=r[code]
            expected=start<=p<=last and (freq=="monthly" or (freq=="quarterly" and date.fromisoformat(p).month in (1,4,7,10)) or (freq=="annual" and p.endswith("-01-01")))
            if not expected:
                if v: raise ValueError(f"{code}: unexpected value outside publisher coverage {p}")
                continue
            if v==".":
                v=""
            if not v and not (p=="2025-10-01" and code=="CPIAUCSL"):
                raise ValueError(f"{code}: unaccounted missing observation {p}")
            prelim=p==last and (md["publisher"]==BEA or m["Release"].startswith(("Z.1","Distributional","Charge-Off","Household Debt Service")))
            status="unavailable" if not v else "preliminary" if prelim else "observed"
            entries.append((p,end(p,freq),v,day,available,md["url"],status))
        define(code,md,entries)

    supplemental={}
    for x in records():
        supplemental.setdefault(x["sid"],[]).append(x)
    for sid,items in supplemental.items():
        x=items[-1]
        md=dict(concept=x["concept"],code=x["code"],frequency=x["frequency"],unit=x["unit"],
                scale=x["scale"],adjustment="NSA",price=x["price"],
                geography=x["geography"],kind=x["kind"],note=x["note"],publisher=x["publisher"],
                rights="reference_only" if x["publisher"]==NYFED else "permitted",url=x["url"],availability=x["url"])
        entries=[]
        for item in items:
            day=item["date"]
            available=(retrieved if day==retrieved.date().isoformat() else
                       datetime.combine(date.fromisoformat(day),time(23,59,59),ZoneInfo("America/New_York")).astimezone(timezone.utc))
            entries.append((item["period"],item["end"],item["value"],day,available.isoformat(),item["url"],item["status"]))
        define(sid,md,entries)

    for name,items in [("series.csv",defs.values()),("sources.csv",sources.values()),("observations.csv",observations)]:
        write(bundle/name,SCHEMAS[name],items)
    (bundle/"preflight.json").write_text(json.dumps(dict(schema_version=1,release_id=RELEASE,chapter=TASK,mode="real",
        approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/6",series=resolved),
        indent=2,ensure_ascii=False)+"\n")

    def at(s,p):
        return panel[s].get(p)
    def change(s,p,n):
        return pct(at(s,p),at(s,lag(p,n)))
    def rolling(s,p,n):
        return mean_complete([at(s,lag(p,i)) for i in range(n)])
    trajectory=[]
    for sid,d in defs.items():
        dates=[p for p,v in panel[sid].items() if v is not None]
        p=max(dates);v=at(sid,p)
        is_month=sid in meta["fred"] and d["frequency"]=="monthly"
        is_q=sid in meta["fred"] and d["frequency"]=="quarterly"
        comparable=True
        prior=at(sid,lag(p,12)) if comparable else None
        rate=d["unit"] in ("percent","ratio")
        row=dict(series_id=sid,concept=d["concept"],unit=d["unit"],adjustment=d["seasonal_adjustment"],
                 latest_period=p,latest_status=indexed[sid,p]["status"],
                 **{str(y):fmt(at(sid,f"{y}-{p[5:]}")) if comparable else "" for y in range(2010,2027)},
                 year_over_year_pct=fmt(pct(v,prior)) if not rate else "",
                 year_over_year_pp=fmt((v-prior)*(100 if d["unit"]=="ratio" else 1)) if rate and prior is not None else "",
                 latest_value=fmt(v),
                 last_4_quarter_mean=fmt(mean_complete([at(sid,lag(p,i*3)) for i in range(4)])) if is_q and d["period_type"]!="stock" else "",
                 last_3_month_mean=fmt(rolling(sid,p,3)) if is_month and d["period_type"]!="stock" else "",
                 last_12_month_mean=fmt(rolling(sid,p,12)) if is_month and d["period_type"]!="stock" else "",
                 since_2019_pct=fmt(pct(v,at(sid,f"2019-{p[5:]}"))) if comparable and not rate else "",
                 since_2022_pct=fmt(pct(v,at(sid,f"2022-{p[5:]}"))) if comparable and not rate else "",
                 since_2019_pp=fmt((v-at(sid,f"2019-{p[5:]}"))*(100 if d["unit"]=="ratio" else 1)) if rate and at(sid,f"2019-{p[5:]}") is not None else "",
                 latest_source_id=indexed[sid,p]["source_id"])
        trajectory.append(row)
    write(out/"rolling_trajectory.csv",list(trajectory[0]),trajectory)


    # Monthly flows use published SAAR levels. Real per-person consumption is
    # sourced quarterly, avoiding an incompatible population denominator.
    monthly=[]
    for p in sorted(panel["DSPI"]):
        base="2019-11-01"
        v={
          "real_dpi_index_2019nov100":100*at("DSPIC96",p)/at("DSPIC96",base),
          "real_dpi_pc_index_2019nov100":100*at("A229RX0",p)/at("A229RX0",base),
          "real_pce_index_2019nov100":100*at("PCEC96",p)/at("PCEC96",base),
          "real_income_ex_transfers_index_2019nov100":100*at("W875RX1",p)/at("W875RX1",base),
          "pce_price_index_2019nov100":100*at("PCEPI",p)/at("PCEPI",base),
          "nominal_dpi_pc_index_2019nov100":100*at("A229RC0",p)/at("A229RC0",base),
          "real_dpi_pc_yoy_pct":change("A229RX0",p,12),
          "real_pce_yoy_pct":change("PCEC96",p,12),
          "saving_rate_12m_mean_pct":rolling("PSAVERT",p,12),
          "transfers_share_personal_income_pct":100*at("PCTR",p)/at("PI",p),
          "compensation_share_personal_income_pct":100*at("W209RC1",p)/at("PI",p),
          "services_share_pce_pct":100*at("PCES",p)/at("PCE",p),
          "durables_share_pce_pct":100*at("PCEDG",p)/at("PCE",p),
          "nondurables_share_pce_pct":100*at("PCEND",p)/at("PCE",p),
        }
        monthly.append(dict(period_start=p,**{k:fmt(x) for k,x in v.items()}))
    write(out/"derived_monthly.csv",list(monthly[0]),monthly)
    quarterly=[]
    for p in sorted(panel["TNWBSHNO"]):
        last=lag(p,-2)
        price=at("PCEPI",last)
        pop=at("POPTHM",last)
        dpi=mean_complete([at("DSPI",lag(p,-i)) for i in range(3)])
        debt=at("ny_total_balance",p)
        v={
            "nominal_networth_hno_usd_trillion":at("TNWBSHNO",p)/1e6,
            "pce_adjusted_networth_hno_2017usd_trillion":at("TNWBSHNO",p)/1e6/(price/100) if price else None,
            "pce_adjusted_household_networth_per_resident_2017usd":at("BOGZ1FL192090005Q",p)*1000/pop/(price/100) if price and pop else None,
            "liabilities_assets_pct":100*at("TLBSHNO",p)/at("TABSHNO",p),
            "z1_debt_annualized_dpi_pct":100*(at("CMDEBT",p)/1000)/dpi if dpi else None,
            "ny_debt_annualized_dpi_pct":100*debt*1000/dpi if debt and dpi else None,
            "ny_real_debt_per_resident_2017usd":debt*1e9/pop/(price/100) if debt and pop and price else None,
            "wealth_share_top10_pct":at("WFRBST01134",p)+at("WFRBSN09161",p),
            "networth_hno_dpi_pct":at("HNONWPDPI",p),
            "real_dpi_pc_q_yoy_pct":change("A229RX0Q048SBEA",p,12),
            "real_pce_pc_q_yoy_pct":change("A794RX0Q048SBEA",p,12),
        }
        quarterly.append(dict(period_start=p,**{k:fmt(x) for k,x in v.items()}))
    write(out/"derived_quarterly.csv",list(quarterly[0]),quarterly)

    claims=[];transforms=[]
    def claim(key,message,parents,method=None,uncertainty="Estimates subject to revision."):
        refs=list(dict.fromkeys(f"{s}.{p}" for s,p in parents))
        srcs=sorted({indexed[s,p]["source_id"] for s,p in parents})
        tid="tr_"+key if method else ""
        if method:
            transforms.append(dict(transform_id=tid,method=method,version="1",
                code_ref="research/v2026.12/CH-04/build.py",parent_observation_ids=";".join(refs),parameters_json="{}",notes=uncertainty))
        claims.append(dict(claim_id="ch04_"+key,release_id=RELEASE,task_id=TASK,claim_text=message,
            evidence_type="derived" if method else "observed",observation_ids=";".join(refs),source_ids=";".join(srcs),
            transform_id=tid,scope="United States",uncertainty=uncertainty,review_status="pending",review_note=""))
    prev=lag(NOV,12);base="2019-11-01";qprev=lag(Q3,12);qb="2019-07-01"
    claim("income",f"November 2026 real DPI per capita ${at('A229RX0',NOV):,.0f} annual rate (2017 dollars), {change('A229RX0',NOV,12):+.2f}% YoY and {pct(at('A229RX0',NOV),at('A229RX0',base)):+.1f}% vs Nov 2019; aggregate real DPI {pct(at('DSPIC96',NOV),at('DSPIC96',base)):+.1f}% since 2019.",
          [(s,p) for s in ("A229RX0","DSPIC96") for p in (NOV,prev,base)],"same-month percentage changes","Aggregate means, not median households.")
    claim("consumption",f"November real PCE {change('PCEC96',NOV,12):+.2f}% YoY; Q3 real PCE per capita {change('A794RX0Q048SBEA',Q3,12):+.2f}% YoY vs real DPI per capita {change('A229RX0Q048SBEA',Q3,12):+.2f}%.",
          [("PCEC96",p) for p in (NOV,prev)]+[(s,p) for s in ("A794RX0Q048SBEA","A229RX0Q048SBEA") for p in (Q3,qprev)],"same-period percent changes","Annualized real flows, not individual matched incomes or spending.")
    claim("saving",f"November personal saving rate {at('PSAVERT',NOV):.1f}% vs {at('PSAVERT',base):.1f}% Nov 2019; last 12-month mean {rolling('PSAVERT',NOV,12):.2f}% vs prior window {rolling('PSAVERT',prev,12):.2f}%.",
          [("PSAVERT",p) for p in [base]+[lag(NOV,i) for i in range(24)]],"arithmetic mean of 12 monthly saving rates","Not share of households that save; not a weighted annual saving rate.")
    claim("prices",f"November 2026 PCE price level {pct(at('PCEPI',NOV),at('PCEPI',base)):+.1f}% above Nov 2019; nominal DPI per person {pct(at('A229RC0',NOV),at('A229RC0',base)):+.1f}%.",
          [(s,p) for s in ("PCEPI","A229RC0") for p in (NOV,base)],"matched-month percentage change","PCE index differs from CPI-U; consumer baskets vary.")
    claim("median",f"2025 real median household money income ${at('MEHOINUSA672N','2025-01-01'):,.0f}, versus ${at('MEHOINUSA672N','2019-01-01'):,.0f} in 2019; 2025 Gini {at('GINIALLRH','2025-01-01'):.3f}.",
          [("MEHOINUSA672N",p) for p in ("2019-01-01","2025-01-01")]+[("GINIALLRH","2025-01-01")],None,"2025 C-CPI-U dollars; annual survey, not BEA tax-adjusted DPI; no 2026 estimate.")
    claim("poverty","2025 official poverty rate 10.2% vs 10.7% in 2024; SPM 13.1%, not statistically different from 2024.",
          [("poverty_official",p) for p in ("2024-01-01","2025-01-01")]+[("poverty_spm","2025-01-01")],None,"Separate measures with different resource definitions and thresholds.")
    claim("wealth",f"Q3 2026 household and nonprofit net worth ${at('TNWBSHNO',Q3)/1e6:.2f}tn vs ${at('TNWBSHNO',qb)/1e6:.2f}tn Q3 2019; published net worth/DPI {at('HNONWPDPI',Q3):.1f}%; approximate PCE-adjusted aggregate wealth {pct(at('TNWBSHNO',Q3)/at('PCEPI',lag(Q3,-2)),at('TNWBSHNO',qb)/at('PCEPI',lag(qb,-2))):+.1f}% since Q3 2019.",
          [(s,p) for s in ("TNWBSHNO","HNONWPDPI") for p in (Q3,qb)]+[("PCEPI",lag(p,-2)) for p in (Q3,qb)],"end-period stock deflated by September PCE index","Approximate stock purchasing power, not official real wealth; includes nonprofits.")
    claim("wealth_quarter",f"Q3 2026 combined net worth fell ${(at('TNWBSHNO',lag(Q3,3))-at('TNWBSHNO',Q3))/1e6:.2f}tn from Q2 even as it remained {change('TNWBSHNO',Q3,12):+.2f}% above Q3 2025. Corporate equities directly held on combined balance sheet ${at('HNOCEA',Q3)/1e6:.2f}tn, real estate ${at('HNOREMQ027S',Q3)/1e6:.2f}tn.",
          [("TNWBSHNO",p) for p in (Q3,lag(Q3,3),qprev)]+[(s,Q3) for s in ("HNOCEA","HNOREMQ027S")],"quarter-on-quarter difference and same-quarter percent change","Mark-to-market levels; no attribution of quarterly moves to a single asset or policy.")
    claim("distribution",f"Q3 2026 modeled wealth shares: top 10% {at('WFRBST01134',Q3)+at('WFRBSN09161',Q3):.1f}%; bottom half {at('WFRBSB50215',Q3):.1f}%; top 0.1% {at('WFRBSTP1300',Q3):.1f}%.",
          [(s,Q3) for s in ("WFRBST01134","WFRBSN09161","WFRBSB50215","WFRBSTP1300")],"sum mutually exclusive top1 and 90–99 wealth shares","DFA estimates based on 2025 SCF; post-2025Q3 modeled; rounded shares.")
    claim("scf", "Real median SCF family net worth increased from $211,100 in 2022 to $215,900 in 2025, while mean increased from $1,164,100 to $1,241,500. Median owners $458,900 vs renters/other $10,600 in 2025.",
          [(s,p) for s in ("scf_networth_median","scf_networth_mean","scf_owner_median","scf_renter_median") for p in ("2022-01-01","2025-01-01")],None,"2025 dollars; SCF families distinct from CPS households; no 2026 estimate.")
    claim("debt",f"NY Fed Q3 2026 credit-report household debt ${at('ny_total_balance',Q3):.3f}tn vs ${at('ny_total_balance',qprev):.3f}tn in Q3 2025; {pct(at('ny_total_balance',Q3),at('ny_total_balance',qprev)):+.2f}% YoY. Any-stage delinquency stock {at('ny_delinquent_stock',Q3):.1f}% vs {at('ny_delinquent_stock',qprev):.1f}%.",
          [(s,p) for s in ("ny_total_balance","ny_delinquent_stock") for p in (Q3,qprev)],"same-quarter percent change","Credit report universe; mortgage data gap/re-reporting affects quarter change; annual releases as published.")
    claim("delinquency","Q3 2026 annualized serious-delinquency transitions: mortgages 1.60%, autos 3.02%, cards 6.87%, student loans 7.72%, total 2.64% (vs 3.03% Q3 2025).",
          [(s,Q3) for s in ("ny_mortgage_serious_flow","ny_auto_serious_flow","ny_card_serious_flow","ny_student_serious_flow","ny_total_serious_flow")]+[("ny_total_serious_flow",qprev)],None,"New 90+ delinquent balance flow, not stock; 2025 student reporting resumption interrupts comparisons.")
    claim("service",f"Q3 2026 aggregate required debt payments {at('TDSP',Q3):.2f}% of DPI vs {at('TDSP',qb):.2f}% Q3 2019. SCF families with payment-to-income above 40% rose from 6.5% in 2022 to 8.6% in 2025.",
          [("TDSP",p) for p in (Q3,qb)]+[("scf_high_dsr",p) for p in ("2022-01-01","2025-01-01")],None,"Aggregate share versus fraction of survey families; cannot directly compare the levels.")
    qrow=next(r for r in quarterly if r["period_start"]==Q3);brow=next(r for r in quarterly if r["period_start"]==qb)
    claim("debt_relative",f"NY Fed debt / annualized quarterly BEA DPI {float(qrow['ny_debt_annualized_dpi_pct']):.1f}% Q3 2026 vs {float(brow['ny_debt_annualized_dpi_pct']):.1f}% Q3 2019.",
          [("ny_total_balance",p) for p in (Q3,qb)]+[("DSPI",lag(p,-i)) for p in (Q3,qb) for i in range(3)],"end-quarter credit-report stock / mean of three monthly nominal DPI SAAR values","Broad benchmark, not a matched borrower debt-to-income ratio; BEA personal sector includes nonprofits.")
    claim("buffers","2025 SHED: 73% reported doing okay or comfortable vs 78% in 2021; 63% would pay a $400 emergency in cash or equivalent vs 68% in 2021; 26% skipped medical treatment due to cost.",
          [(s,p) for s in ("shed_okay","shed_cash400") for p in ("2021-01-01","2025-01-01")]+[("shed_skip_medical","2025-01-01")],None,"Self-reported hypothetical response; cash equivalent includes card paid in full at next statement.")
    claim("ce_budget","2025 CE mean income before taxes $110,847, expenditures $81,905. Housing $27,790 (33.9% of all expenditures), food $10,633, transportation $13,492 and health $6,470. Lowest income quintile mean pretax income $18,125 and spending $37,935; highest $286,188 and $159,512.",
          [(s,"2025-01-01") for s in ("ce_income","ce_spending","ce_housing","ce_food","ce_transport","ce_health","ce_q1_income","ce_q1_spending","ce_q5_income","ce_q5_spending")],"housing expenditure / total expenditure","Consumer unit survey means, not BEA personal sector; change in composition and income measurement. Difference of means is not saving or household budget deficit. Oct–Nov 2025 missing collection, adjusted weights.")
    write(bundle/"claims.csv",SCHEMAS["claims.csv"],claims);write(bundle/"transforms.csv",SCHEMAS["transforms.csv"],transforms)
    b=validate_bundle(bundle);snapshot=freeze(bundle,out/"snapshots");verify(snapshot)
    draw_charts(out,panel,monthly,quarterly)
    print(f"{len(b.series)} series; {len(b.observations)} observations/status rows; {len(b.claims)} claims; {len(b.transforms)} transforms")
    print("Validated, frozen, and verified:",snapshot)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
