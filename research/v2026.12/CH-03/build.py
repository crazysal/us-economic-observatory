"""Build CH-03 from the frozen monthly / quarterly panel and selected facts."""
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
DATA = ROOT / "data/processed/v2026.12/CH-03"
sys.path.insert(0, str(ROOT))
from tools.vintage import SCHEMAS, validate_bundle, freeze, verify
from supplemental import records, BLS, CGC, NYFED
from charts import draw_charts

RELEASE = "v2026.12"
TASK = "CH-03"
PRELIM = {"Employment Situation", "State Employment and Unemployment",
          "State and Metro Area Employment, Hours, and Earnings (Not a Press Release)",
          "Job Openings and Labor Turnover Survey"}
REGIONS = dict(CANA="06",AZNA="04",FLNA="12",NVNA="32",NYNA="36",TXNA="48",WANA="53",
               SMS06000005000000001="06",SANF806NA="MSA_41860",SANJ906NAN="MSA_41940",
               SEAT653NA="MSA_42660",AUST448NA="MSA_12420")
RIGHTS = "https://www.bls.gov/bls/linksite.htm"
NOV = "2026-11-01"
OCT = "2026-10-01"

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
    m=d.month+(2 if freq=="quarterly" else 0)
    return f"{d.year:04d}-{m:02d}-{calendar.monthrange(d.year,m)[1]:02d}"

def fmt(x):
    return "" if x is None else f"{x:.3f}"

def pct(a,b):
    return 100*(a/b-1) if a is not None and b is not None and b>0 else None

def mean_complete(values):
    return mean(values) if values and all(v is not None for v in values) else None

def official_release(release):
    return {"Employment Situation":"https://www.bls.gov/news.release/archives/empsit_12042026.htm",
            "Job Openings and Labor Turnover Survey":"https://www.bls.gov/news.release/archives/jolts_12012026.htm",
            "Employment Cost Index":"https://www.bls.gov/news.release/archives/eci_10302026.htm",
            "Consumer Price Index":"https://www.bls.gov/news.release/archives/cpi_12102026.htm",
            "State Employment and Unemployment":"https://www.bls.gov/news.release/archives/laus_12182026.htm"}.get(release,"https://www.bls.gov/sae/")

def metadata(code,m):
    title,units,release=m["Title"],m["Units"],m["Release"]
    cps=(release=="Employment Situation" and not title.startswith(("All Employees","Average ")))
    ces=title.startswith(("All Employees","Average "))
    if units=="Thousands of Persons":
        unit,scale,kind=("thousand jobs" if ces else "thousand persons"),1000,"stock"
    elif units=="Level in Thousands":
        unit,scale,kind="thousand positions" if "Openings" in title else "thousand events",1000,"stock" if "Openings" in title else "flow"
    elif units in ("Percent","Rate"):
        unit,scale,kind="percent",1,"rate"
    elif units.startswith("Index"):
        unit,scale,kind=units,1,"index"
    elif units=="Dollars per Hour":
        unit,scale,kind="USD/hour",1,"rate"
    elif units=="Hours":
        unit,scale,kind="hours/week",1,"rate"
    else:
        raise ValueError((code,units))
    note = ("CES establishment payroll jobs, not unique employed people; benchmarked/revised. "
            if ces else "CPS household survey; population-control breaks; October 2025 not collected. " if cps else
            "JOLTS openings are end-month stock; hires and separations are within-month gross events. "
            if release=="Job Openings and Labor Turnover Survey" else
            "ECI fixed employment-weight index; not average wage. " if release=="Employment Cost Index" else
            "CPI-U all items; October 2025 observation unavailable. ")
    if code.startswith("JTU"):
        note += "NSA Information; compare identical calendar months or complete 12-month means."
    if code=="SANJ906NAN":
        note += "NSA metro series; compare same-month values only; do not compare raw monthly fluctuations with SA series."
    if code.startswith("CES605415"):
        note += "Subset of professional and business services, not Information; do not add to supersector total."
    if code in ("USWTRADE","USTRADE"):
        note += "Subset of trade, transportation and utilities."
    if ces and unit.startswith("USD"):
        note += "Average earnings include composition changes; not matched-worker pay."
    price="nominal" if unit.startswith("USD") or release=="Employment Cost Index" else "not applicable"
    return dict(concept=title,code=code,frequency=m["Frequency"].lower(),unit=unit,scale=scale,
                adjustment="NSA" if m["Seasonal Adjustment"].startswith("Not") else "SA",
                price=price,geography=REGIONS.get(code,"US"),kind=kind,note=note.strip(),
                publisher=BLS,rights="permitted",url=f"https://fred.stlouisfed.org/data/{code}",
                availability=f"https://fred.stlouisfed.org/data/{code}")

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
            period_type=m["kind"],aggregation_rule="Matched periods; complete-window means only; rates in percentage points",
            revision_policy="Freeze displayed December 2026 vintage; never overwrite; later restatements separate",
            start_date=a,end_date=b,break_note=m["note"])
        defs[sid]=d
        resolved.append(dict(series_id=sid,definition_version="1",source_key=m["publisher"],selector=m["code"],
            geographies=[m["geography"]],redistribution_status=m["rights"],
            vintage_strategy="Displayed FRED last-update or specific publication date; NY Fed snapshot observed on retrieval. Preserve selected factual values only.",
            coverage_note=m["note"],definition_evidence_url=m["url"],
            vintage_evidence_url=m["availability"],rights_evidence_url=RIGHTS if m["publisher"]==BLS else m["url"]))
        panel[sid]={}
        for start,finish,value,day,available,url,status in entries:
            source_id=f"src_{sid}_{day}_{status}"
            vintage=f"{day} displayed vintage"
            if source_id not in sources:
                sources[source_id]=dict(source_id=source_id,release_id=RELEASE,publisher=m["publisher"],
                    title=m["concept"],series_code=m["code"],source_url=url,data_access_url=url,
                    frequency=m["frequency"],unit=m["unit"],scale=m["scale"],geography=m["geography"],
                    seasonal_adjustment=m["adjustment"],price_basis=m["price"],data_vintage=vintage,
                    release_date=day,available_at_utc=available,availability_ref=url,retrieved_at_utc=fetched,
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
            expected=start<=p<=last and (freq=="monthly" or date.fromisoformat(p).month in (1,4,7,10))
            if not expected:
                if v: raise ValueError(f"{code}: unexpected value outside publisher coverage {p}")
                continue
            if not v and not (p=="2025-10-01" and (code.startswith("LNS") or code in
                {"UNRATE","U6RATE","CIVPART","EMRATIO","CLF16OV","CE16OV","UNEMPLOY","CNP16OV","CPIAUCSL"})):
                raise ValueError(f"{code}: unaccounted missing observation {p}")
            cps= m["Release"]=="Employment Situation" and not m["Title"].startswith(("All Employees","Average "))
            prelim=m["Release"] in PRELIM and not cps and (p==last or
                     (m["Release"]=="Employment Situation" and p==lag(last,1)))
            status="unavailable" if not v else "preliminary" if prelim else "observed"
            entries.append((p,end(p,freq),v,day,available,md["url"],status))
        define(code,md,entries)

    supplemental={}
    for x in records():
        supplemental.setdefault(x["sid"],[]).append(x)
    for sid,items in supplemental.items():
        x=items[-1]
        md=dict(concept=x["concept"],code=x["code"],frequency=x["frequency"],unit=x["unit"],
                scale=x["scale"],adjustment="NSA",price="nominal" if x["unit"].startswith("USD") else "not applicable",
                geography=x["geography"],kind=x["kind"],note=x["note"],publisher=x["publisher"],
                rights="permitted" if x["publisher"]==BLS else "reference_only",url=x["url"],availability=x["url"])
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
        approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/7",series=resolved),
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
        comparable=is_month or is_q or sid.startswith(("oews_","challenger_"))
        prior=at(sid,lag(p,12)) if comparable else None
        rate=d["unit"]=="percent"
        row=dict(series_id=sid,concept=d["concept"],unit=d["unit"],adjustment=d["seasonal_adjustment"],
                 latest_period=p,latest_status=indexed[sid,p]["status"],
                 **{str(y):fmt(at(sid,f"{y}-{p[5:]}")) if comparable else "" for y in range(2010,2027)},
                 year_over_year_pct=fmt(pct(v,prior)) if not rate else "",
                 year_over_year_pp=fmt(v-prior) if rate and prior is not None else "",
                 latest_value=fmt(v),
                 last_3_month_mean=fmt(rolling(sid,p,3)) if is_month else "",
                 last_12_month_mean=fmt(rolling(sid,p,12)) if is_month else "",
                 since_2019_pct=fmt(pct(v,at(sid,f"2019-{p[5:]}"))) if comparable and not rate else "",
                 since_2022_pct=fmt(pct(v,at(sid,f"2022-{p[5:]}"))) if comparable and not rate else "",
                 latest_source_id=indexed[sid,p]["source_id"])
        trajectory.append(row)
    write(out/"rolling_trajectory.csv",list(trajectory[0]),trajectory)

    # Same-month window comparisons; payroll jobs are stocks, not cumulative hires.
    sectors=["USEHS","USPBS","USCONS","USTPU","MANEMP","USFIRE","USINFO","USLAH","USMINE","USGOVT"]
    sect=[]
    for s in sectors:
        sect.append(dict(series_id=s,concept=defs[s]["concept"],nov_2026_thousand=at(s,NOV),
                         yoy_change_thousand=at(s,NOV)-at(s,lag(NOV,12)),
                         change_since_nov_2022_thousand=at(s,NOV)-at(s,"2022-11-01"),
                         yoy_pct=fmt(change(s,NOV,12))))
    residual=(at("PAYEMS",NOV)-at("PAYEMS",lag(NOV,12)))-sum(r["yoy_change_thousand"] for r in sect)
    sect.append(dict(series_id="residual",concept="Other services + rounding/independent seasonal adjustment",
                     nov_2026_thousand="",yoy_change_thousand=residual,
                     change_since_nov_2022_thousand="",yoy_pct=""))
    write(out/"sector_changes.csv",list(sect[0]),sect)

    derived=[]
    for p in dates_for(panel["PAYEMS"]):
        v={
          "payroll_yoy_thousand":at("PAYEMS",p)-at("PAYEMS",lag(p,12)) if at("PAYEMS",lag(p,12)) is not None else None,
          "payroll_3m_avg_net_thousand":(at("PAYEMS",p)-at("PAYEMS",lag(p,3)))/3 if at("PAYEMS",lag(p,3)) is not None else None,
          "openings_per_unemployed":at("JTSJOL",p)/at("UNEMPLOY",p) if at("JTSJOL",p) and at("UNEMPLOY",p) else None,
          "real_hourly_2019nov100":100*(at("CES0500000003",p)/at("CPIAUCSL",p))/(at("CES0500000003","2019-11-01")/at("CPIAUCSL","2019-11-01")) if at("CPIAUCSL",p) else None,
          "private_nominal_weekly_payroll_proxy_usd_bn":at("USPRIV",p)*at("CES0500000003",p)*at("AWHAETP",p)/1e6,
          "information_12m_mean_hires_thousand":rolling("JTU5100HIL",p,12),
          "information_12m_mean_layoffs_thousand":rolling("JTU5100LDL",p,12),
          "information_12m_mean_openings_thousand":rolling("JTU5100JOL",p,12)}
        derived.append(dict(period_start=p,**{k:fmt(x) for k,x in v.items()}))
    write(out/"derived_monthly.csv",list(derived[0]),derived)

    claims=[];transforms=[]
    def claim(key,message,parents,method=None,uncertainty="Survey estimates are subject to revision."):
        refs=list(dict.fromkeys(f"{s}.{p}" for s,p in parents))
        srcs=sorted({indexed[s,p]["source_id"] for s,p in parents})
        tid="tr_"+key if method else ""
        if method:
            transforms.append(dict(transform_id=tid,method=method,version="1",
                code_ref="research/v2026.12/CH-03/build.py",parent_observation_ids=";".join(refs),parameters_json="{}",notes=uncertainty))
        claims.append(dict(claim_id="ch03_"+key,release_id=RELEASE,task_id=TASK,claim_text=message,
            evidence_type="derived" if method else "observed",observation_ids=";".join(refs),source_ids=";".join(srcs),
            transform_id=tid,scope="US unless explicitly regional",uncertainty=uncertainty,review_status="pending",review_note=""))
    prev=lag(NOV,12)
    claim("payroll",f"November 2026 nonfarm payrolls {at('PAYEMS',NOV)/1000:.3f}m; month change {(at('PAYEMS',NOV)-at('PAYEMS',OCT)):+,.0f}k; year change {(at('PAYEMS',NOV)-at('PAYEMS',prev)):+,.0f}k ({change('PAYEMS',NOV,12):+.2f}%).",
        [("PAYEMS",p) for p in (NOV,OCT,prev)],"level differences and percent change","CES jobs, not persons; Oct/Nov preliminary; BLS December 4 release cross-check.")
    claim("sector",f"Private education and health services added {at('USEHS',NOV)-at('USEHS',prev):.0f}k jobs YoY; Information lost {at('USINFO',prev)-at('USINFO',NOV):.0f}k. Aggregate net growth therefore masks sector differences.",
        [(s,p) for s in ("USEHS","USINFO") for p in (NOV,prev)],"same-month level changes")
    peak=max(panel["USINFO"],key=panel["USINFO"].get)
    claim("information",f"October 2026 Information employment {at('USINFO',OCT)/1000:.3f}m, {change('USINFO',OCT,12):+.2f}% YoY; November {at('USINFO',NOV)/1000:.3f}m, {pct(at('USINFO',NOV),at('USINFO',peak)):+.1f}% from {peak[:7]} peak.",
        [("USINFO",p) for p in (OCT,lag(OCT,12),NOV,peak)],"same-month percent change and panel peak comparison","Information NAICS 51 is not the technology occupation universe; within observed 2010–26 window.")
    claim("household",f"Nov 2026 U-3 {at('UNRATE',NOV):.1f}% vs {at('UNRATE',prev):.1f}% Nov 2025; U-6 {at('U6RATE',NOV):.1f}% vs {at('U6RATE',prev):.1f}%. Employment-population ratio {at('EMRATIO',NOV):.1f}% vs {at('EMRATIO','2019-11-01'):.1f}% in Nov 2019; prime-age equivalent {at('LNS12300060',NOV):.1f}% vs {at('LNS12300060','2019-11-01'):.1f}%.",
        [(s,p) for s,ps in [("UNRATE",(NOV,prev)),("U6RATE",(NOV,prev)),("EMRATIO",(NOV,"2019-11-01")),("LNS12300060",(NOV,"2019-11-01"))] for p in ps],None,
        "CPS population controls may shift level estimates; rates are more comparable; October 2025 missing.")
    claim("durations",f"November long-term unemployed (27+ weeks) were {at('LNS13025703',NOV):.1f}% of unemployed vs {at('LNS13025703',prev):.1f}% prior year; ages 20–24 unemployment {at('LNS14000036',NOV):.1f}%.",
        [("LNS13025703",NOV),("LNS13025703",prev),("LNS14000036",NOV)],None,"Age is not educational attainment; not directly comparable to recent graduate measure.")
    claim("turnover",f"October 2026 openings {at('JTSJOL',OCT)/1000:.3f}m; hires {at('JTSHIL',OCT)/1000:.3f}m; layoffs/discharges {at('JTSLDL',OCT)/1000:.3f}m. Openings per unemployed {at('JTSJOL',OCT)/at('UNEMPLOY',OCT):.2f}. Hires rate {at('JTSHIR',OCT):.1f}% vs {at('JTSHIR','2019-10-01'):.1f}% in Oct 2019.",
        [(s,OCT) for s in ("JTSJOL","JTSHIL","JTSLDL","UNEMPLOY","JTSHIR")]+[("JTSHIR","2019-10-01")],"matched stock ratio and rates","JOLTS openings not hires; flows count events not unique people; Oct 2025 CPS unavailable.")
    claim("wages",f"Private average hourly earnings in November ${at('CES0500000003',NOV):.2f}; nominal YoY {change('CES0500000003',NOV,12):+.2f}%; CPI-U YoY {change('CPIAUCSL',NOV,12):+.2f}%; CPI-adjusted hourly change {pct(at('CES0500000003',NOV)/at('CPIAUCSL',NOV),at('CES0500000003',prev)/at('CPIAUCSL',prev)):+.2f}%.",
        [(s,p) for s in ("CES0500000003","CPIAUCSL") for p in (NOV,prev)],"ratio of earnings to CPI levels","Average composition-sensitive earnings, not median wage or full compensation.")
    info_series=("JTU5100JOL","JTU5100HIL","JTU5100LDL")
    claim("info_turnover",f"Information 12 months through October 2026 vs prior 12 months: average monthly openings {rolling(info_series[0],OCT,12):.1f}k vs {rolling(info_series[0],lag(OCT,12),12):.1f}k; hires {rolling(info_series[1],OCT,12):.1f}k vs {rolling(info_series[1],lag(OCT,12),12):.1f}k; layoffs/discharges {rolling(info_series[2],OCT,12):.1f}k vs {rolling(info_series[2],lag(OCT,12),12):.1f}k.",
        [(c,lag(OCT,j)) for c in info_series for j in range(24)],"complete 12-month mean, NSA",
        "End-month openings stock; gross monthly hires and layoffs events; not job-to-job conversions.")
    claim("labor_force",f"November civilian labor force {at('CLF16OV',NOV)/1000:.3f}m vs {at('CLF16OV',prev)/1000:.3f}m one year prior; household employment {at('CE16OV',NOV)/1000:.3f}m vs {at('CE16OV',prev)/1000:.3f}m. Participation {at('CIVPART',NOV):.1f}% vs {at('CIVPART',prev):.1f}%.",
        [(s,p) for s in ("CLF16OV","CE16OV","CIVPART") for p in (NOV,prev)],None,
        "CPS level changes not population-control adjusted; fewer people in the measured labor force, not proof of net emigration or individual exits.")
    claim("wage_bill",f"Private weekly wage-bill proxy rose from ${at('USPRIV',prev)*at('CES0500000003',prev)*at('AWHAETP',prev)/1e6:.1f}bn to ${at('USPRIV',NOV)*at('CES0500000003',NOV)*at('AWHAETP',NOV)/1e6:.1f}bn, November 2025 to November 2026. Civilian ECI total compensation index rose {pct(at('ECIALLCIV','2026-07-01'),at('ECIALLCIV','2025-07-01')):.2f}% YoY in Q3.",
        [(s,p) for s in ("USPRIV","CES0500000003","AWHAETP") for p in (NOV,prev)]+[("ECIALLCIV",p) for p in ("2025-07-01","2026-07-01")],
        "payroll times hours times hourly pay; ECI same-quarter relative change","Wage bill proxy excludes benefits; ECI fixed-weight compensation index; not payroll tax or BEA compensation.")
    claim("occupation",f"US May 2025 software developers {at('oews_us_software_dev_jobs','2025-05-01'):,.0f} versus {at('oews_us_software_dev_jobs','2022-05-01'):,.0f} in May 2022; San Jose MSA {at('oews_sj_software_dev_jobs','2025-05-01'):,.0f} vs {at('oews_sj_software_dev_jobs','2024-05-01'):,.0f} May 2024.",
        [("oews_us_software_dev_jobs","2025-05-01"),("oews_us_software_dev_jobs","2022-05-01"),("oews_sj_software_dev_jobs","2025-05-01"),("oews_sj_software_dev_jobs","2024-05-01")],None,
        "OEWS multi-panel estimates, not current 2026 payroll; occupational not industry series.")
    claim("graduates","Q3 2026 recent college graduate unemployment 5.2%; underemployment 42.5%.",
        [("recent_grad_unrate","2026-07-01"),("recent_grad_under","2026-07-01")],None,"NY Fed ages 22–27; two distinct denominators; latest headline only.")
    claim("announced",f"Challenger Jan–Nov 2026 technology announced cuts {at('challenger_tech','2026-01-01'):,.0f} ({pct(at('challenger_tech','2026-01-01'),at('challenger_tech','2025-01-01')):+.1f}% YoY); all-industry cuts {at('challenger_total','2026-01-01'):,.0f} ({pct(at('challenger_total','2026-01-01'),at('challenger_total','2025-01-01')):+.1f}%).",
        [(s,p) for s in ("challenger_tech","challenger_total") for p in ("2025-01-01","2026-01-01")],"matched YTD percent change","Announcements by US-based employers, not realized layoffs or uniquely U.S. jobs; not same as NAICS Information.")
    claim("qcew","QCEW June 2026 national covered jobs +0.5% YoY; Q2 average weekly wage +4.5%. Santa Clara County covered employment +1.9%, average weekly wage +19.8%.",
        [(f"qcew_{g}_{s}",p) for g in ("US","06085") for s,p in (("jobs_yoy","2026-06-01"),("wage_yoy","2026-04-01"))],None,
        "QCEW is UI-covered jobs; wages include stock compensation and bonuses where reported, not typical individual earnings.")
    claim("regional",f"Nov payrolls vs Nov 2019: Texas {pct(at('TXNA',NOV),at('TXNA','2019-11-01')):+.1f}%; California {pct(at('CANA',NOV),at('CANA','2019-11-01')):+.1f}%; Austin MSA {pct(at('AUST448NA',NOV),at('AUST448NA','2019-11-01')):+.1f}%; San Francisco MSA {pct(at('SANF806NA',NOV),at('SANF806NA','2019-11-01')):+.1f}%.",
        [(s,p) for s in ("TXNA","CANA","AUST448NA","SANF806NA") for p in (NOV,"2019-11-01")],"matched month percentage change","Selected geographies; area definitions and historical revisions may affect comparisons.")
    write(bundle/"claims.csv",SCHEMAS["claims.csv"],claims);write(bundle/"transforms.csv",SCHEMAS["transforms.csv"],transforms)
    b=validate_bundle(bundle);snapshot=freeze(bundle,out/"snapshots");verify(snapshot)
    draw_charts(out,panel,sect,derived)
    print(f"{len(b.series)} series; {len(b.observations)} observations/status rows; {len(b.claims)} claims; {len(b.transforms)} transforms")
    print("Validated, frozen, and verified:",snapshot)

def dates_for(series):
    return sorted(series)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
