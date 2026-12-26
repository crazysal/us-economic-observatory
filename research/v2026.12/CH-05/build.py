"""Build CH-05 from the frozen monthly / quarterly panel and selected facts."""
from __future__ import annotations

import argparse
import calendar
import csv
import json
from datetime import date, datetime, time, timezone, timedelta
from pathlib import Path
from shutil import copyfile
from statistics import mean
from zoneinfo import ZoneInfo
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / "data/processed/v2026.12/CH-05"
sys.path.insert(0, str(ROOT))
from tools.vintage import SCHEMAS, validate_bundle, freeze, verify
from supplemental import records, BOG, CENSUS, FHFA, HUD, FREDDIE, NAR, MSCI, ZILLOW
from charts import draw_charts

RELEASE = "v2026.12"
TASK = "CH-05"
BEA="U.S. Bureau of Economic Analysis"
BLS="U.S. Bureau of Labor Statistics"
RIGHTS={BEA:"https://www.bea.gov/help/faq/145",
        BOG:"https://www.federalreserve.gov/disclaimer.htm",
        CENSUS:"https://www.census.gov/about/policies/citation.html",
        BLS:"https://www.bls.gov/bls/linksite.htm",
        FHFA:"https://www.fhfa.gov/faqs/hpi?tab=coverage", HUD:"https://www.census.gov/about/policies/citation.html", FREDDIE:"https://www.freddiemac.com/pmms/pmms_archives", NAR:"https://www.nar.realtor/terms-of-use", MSCI:"https://www.federalreserve.gov/disclaimer.htm", ZILLOW:"https://www.zillow.com/z/corp/terms/"}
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
    adj=m["Seasonal Adjustment"]
    adjustment="NSA" if adj.startswith("Not") else "SAAR" if adj.endswith("Annual Rate") else "SA"
    geo={
      "CASTHPI":"US-CA","TXSTHPI":"US-TX","WASTHPI":"US-WA","AZSTHPI":"US-AZ",
      "NVSTHPI":"US-NV","NYSTHPI":"US-NY","FLSTHPI":"US-FL",
      "ATNHPIUS41940Q":"MSA-41940","ATNHPIUS12420Q":"MSA-12420",
    }.get(code,"US")
    price="not applicable";scale=1
    if code=="POPTHM": unit,scale,kind="thousand persons",1000,"stock"
    elif code=="A229RC0": unit,kind,price="USD/person","flow_rate","nominal"
    elif code=="MEHOINUSA646N": unit,kind,price="USD","flow","nominal"
    elif units.startswith("Index"): unit,kind=units,"index"
    elif units=="Percent": unit,kind="percent","rate"
    elif units=="Months' Supply": unit,kind="months","duration"
    elif units in ("Thousands of Units","Thousands"):
        unit,scale,kind="thousand units",1000,"flow_rate" if adjustment=="SAAR" else "stock"
    elif units=="Billions of U.S. Dollars": unit,scale,kind,price="USD billion",10**9,"stock","nominal"
    elif units=="Millions of Dollars": unit,scale,kind,price="USD million",10**6,"flow_rate","nominal"
    elif units=="Dollars": unit,kind,price="USD","rate","nominal"  # sales-price median per home, not a payment flow
    else: raise ValueError((code,units))
    if publisher==FHFA:
        note="FHFA repeat-transaction index; purchase-only SA monthly for HPIPONM226S; all-transactions includes refinance appraisals, NSA quarterly; compare within definition."
    elif publisher==BLS:
        note="CPI-U price index, all urban consumers. Rent of primary residence measures occupied-unit rent; OER imputes owner housing services, not mortgage payments. October 2025 unavailable; never interpolate."
    elif publisher==HUD:
        note="Census/HUD survey. New-residential construction and sales flow levels SAAR; end-month inventory/under-construction stocks SA. Median price NSA and composition-sensitive. Latest estimates subject to revision; sampling error."
        if code.startswith("PERMIT"): note+=" Dec 23 revised permit release supersedes Dec 17 preliminary."
    elif publisher==CENSUS:
        note="Census Housing Vacancy Survey inventory or tenure estimates, NSA; sample uncertainty and pandemic collection disruptions."
        if code=="MEHOINUSA646N": note="Census CPS ASEC nominal median household pretax money income, reused CH-04; annual. Not a matched homebuyer income."
        if release.startswith("Total Construction") or "Construction Spending" in title: note="Value of construction put in place, nominal SAAR, includes applicable public/private spending; not property values or physical starts. Office classification includes data centers; commercial category is retail/wholesale and selected service buildings, not all CRE."
    elif publisher==BOG:
        note="Federal Reserve commercial bank balance or delinquency series; delinquency = 30+ days past due or nonaccrual. CRE loans exclude nonbank lenders; all-bank CRE delinquency excludes farmland; not identical universe to outstanding CRE balance."
        if code=="MDSP": note="Required mortgage payments divided by disposable personal income, aggregate; new credit-bureau-based methodology with back series (CH-04)."
    elif publisher==BEA:
        note="BEA annualized disposable personal income per person (mean) or population denominator, same vintage as CH-04."
    else: raise ValueError(publisher)
    return dict(concept=title,code=code,frequency=m["Frequency"].split(",")[0].lower(),
        unit=unit,scale=scale,adjustment=adjustment,price=price,geography=geo,kind=kind,
        note=note,publisher=publisher,rights="permitted",url=f"https://fred.stlouisfed.org/data/{code}",availability=f"https://fred.stlouisfed.org/data/{code}")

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
            vintage_strategy="Displayed FRED last-update or specific publication date; Selected PMMS, ACS, NAR, FSR and Zillow factual observations as published; no bulk proprietary dataset.",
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
                    release_date=day,available_at_utc=available,availability_ref=url,retrieved_at_utc=meta.get("reused_from_CH04",{}).get(sid,fetched) if sid in meta["fred"] else meta["supplemental_retrieved_at"],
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
            if not v and not (p=="2025-10-01" and md["publisher"]==BLS):
                raise ValueError(f"{code}: unaccounted missing observation {p}")
            prelim=p==last and (md["publisher"] in (FHFA,HUD,BEA,BOG) or "Construction Spending" in md["concept"])
            status="unavailable" if not v else "preliminary" if prelim else "observed"
            entries.append((p,end(p,freq),v,day,available,md["url"],status))
        define(code,md,entries)

    supplemental={}
    for x in records():
        supplemental.setdefault(x["sid"],[]).append(x)
    for sid,items in supplemental.items():
        x=items[-1]
        md=dict(concept=x["concept"],code=x["code"],frequency=x["frequency"],unit=x["unit"],
                scale=x["scale"],adjustment=x.get("adjustment","NSA"),price=x["price"],
                geography=x["geography"],kind=x["kind"],note=x["note"],publisher=x["publisher"],
                rights="reference_only" if x["publisher"] in (FREDDIE,NAR,MSCI,ZILLOW) else "permitted",url=x["url"],availability=x["url"])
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
        approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/10",series=resolved),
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
        comparable=d["frequency"] != "weekly"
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


    def ratio(a,b):
        return a/b if a is not None and b not in (None,0) else None
    def reb(s,p,b):
        x=ratio(at(s,p),at(s,b))
        return 100*x if x is not None else None
    def payment(price,rate):
        r=rate/1200
        return price*.8*r/(1-(1+r)**-360) if r else price*.8/360
    SEP="2026-09-01"; base="2019-11-01"; qb="2019-07-01"; qprev="2025-07-01"
    monthly=[]
    for p in sorted(panel["CPIAUCSL"]):
        v={
            "house_purchase_index_2019sep100":reb("HPIPONM226S",p,"2019-09-01"),
            "house_purchase_real_index_2019sep100":100*ratio(ratio(at("HPIPONM226S",p),at("CPIAUCSL",p)),ratio(at("HPIPONM226S","2019-09-01"),at("CPIAUCSL","2019-09-01"))) if at("HPIPONM226S",p) is not None and at("CPIAUCSL",p) is not None else None,
            "purchase_hpi_yoy_pct":change("HPIPONM226S",p,12),
            "new_median_real_2019nov_usd":at("MSPNHSUS",p)*at("CPIAUCSL",base)/at("CPIAUCSL",p) if at("MSPNHSUS",p) is not None and at("CPIAUCSL",p) is not None else None,
            "rent_yoy_pct":change("CUSR0000SEHA",p,12),
            "oer_yoy_pct":change("CUSR0000SEHC",p,12),
            "cpi_yoy_pct":change("CPIAUCSL",p,12),
            **{s.lower()+"_index_2019nov100":reb(s,p,base) for s in ("CUSR0000SEHA","CUSR0000SEHC","CUSR0000SAH1","CUSR0000SEHF01","CUSR0000SEHF02","CPIAUCSL","A229RC0")},
            **{s.lower()+"_12m_mean_saar":rolling(s,p,12) for s in ("PERMIT","HOUST","COMPUTSA","HOUST1F","HOUST5F","COMPU1USA","COMPU5MUSA","HSN1F")},
            "new_median_to_annual_dpi_per_person":ratio(at("MSPNHSUS",p),at("A229RC0",p)),
        }
        monthly.append(dict(period_start=p,**{k:fmt(x) for k,x in v.items()}))
    write(out/"derived_monthly.csv",list(monthly[0]),monthly)
    quarterly=[]
    for p in sorted(panel["USSTHPI"]):
        e=lag(p,-2)
        v={
            **{s.lower()+"_index_2019q3100":reb(s,p,qb) for s in ("USSTHPI","CASTHPI","TXSTHPI","WASTHPI","AZSTHPI","NVSTHPI","NYSTHPI","FLSTHPI","ATNHPIUS41940Q","ATNHPIUS12420Q")},
            **{s.lower()+"_yoy_pct":change(s,p,12) for s in ("USSTHPI","CASTHPI","TXSTHPI","WASTHPI","AZSTHPI","NVSTHPI","NYSTHPI","FLSTHPI","ATNHPIUS41940Q","ATNHPIUS12420Q")},
            "housing_units_per_1000_residents":1000*ratio(at("ETOTALUSQ176N",p),at("POPTHM",e)) if at("POPTHM",e) else None,
            "occupied_units_per_1000_residents":1000*ratio(at("EOWNOCCUSQ176N",p)+at("ERNTOCCUSQ176N",p),at("POPTHM",e)) if at("POPTHM",e) else None,
        }
        quarterly.append(dict(period_start=p,**{k:fmt(x) for k,x in v.items()}))
    write(out/"derived_quarterly.csv",list(quarterly[0]),quarterly)
    # Selected last November survey rate; new-house median prices are actual
    # transactions, not a constant-quality price metric. Fixed nominal price
    # isolates rate effect; second series shows composition-sensitive median payment.
    affordability=[]
    pmms_dates={}
    for p,rate in sorted(panel["pmms_30yr"].items()):
        obs=indexed["pmms_30yr",p];day=obs["period_end"];month=day[:7]+"-01"
        if day[5:7]!="11": continue
        y=int(day[:4]);pmms_dates[y]=p
        price=at("MSPNHSUS",month)
        pi=payment(price,rate);fixed=payment(400000,rate)
        income=at("MEHOINUSA646N",f"{y}-01-01")
        dpipc=at("A229RC0",month)
        affordability.append(dict(year=y,pmms_release_date=day,rate_percent=fmt(rate),new_home_median_usd=fmt(price),
            fixed_400k_payment_usd=fmt(fixed),new_median_payment_usd=fmt(pi),median_household_income_usd=fmt(income),
            pi_share_of_median_annual_household_income_pct=fmt(1200*pi/income if income else None),
            nominal_dpi_per_person_annualized_usd=fmt(dpipc),
            pi_index_2019=fmt(100*pi/payment(at("MSPNHSUS",base),3.68)),
            nominal_dpi_person_index_2019=fmt(reb("A229RC0",month,base))))
    write(out/"affordability.csv",list(affordability[0]),affordability)
    claims=[];transforms=[]
    def claim(key,message,parents,method=None,uncertainty="Estimates subject to revision."):
        refs=list(dict.fromkeys(f"{s}.{p}" for s,p in parents))
        srcs=sorted({indexed[s,p]["source_id"] for s,p in parents})
        tid="tr_"+key if method else ""
        if method:
            transforms.append(dict(transform_id=tid,method=method,version="1",
                code_ref="research/v2026.12/CH-05/build.py",parent_observation_ids=";".join(refs),parameters_json="{}",notes=uncertainty))
        claims.append(dict(claim_id="ch05_"+key,release_id=RELEASE,task_id=TASK,claim_text=message,
            evidence_type="derived" if method else "observed",observation_ids=";".join(refs),source_ids=";".join(srcs),
            transform_id=tid,scope="United States unless named otherwise",uncertainty=uncertainty,review_status="pending",review_note=""))
    prev=lag(NOV,12)
    claim("house_prices",f"FHFA monthly purchase-only HPI September 2026 {change('HPIPONM226S',SEP,12):+.1f}% YoY and {pct(at('HPIPONM226S',SEP),at('HPIPONM226S','2019-09-01')):+.1f}% since Sep 2019; CPI-adjusted {pct(at('HPIPONM226S',SEP)/at('CPIAUCSL',SEP),at('HPIPONM226S','2019-09-01')/at('CPIAUCSL','2019-09-01')):+.1f}% since 2019.",
        [("HPIPONM226S",p) for p in (SEP,lag(SEP,12),"2019-09-01")]+[("CPIAUCSL",p) for p in (SEP,"2019-09-01")],"matched September percentage change; divide HPI by CPI then rebase","National purchase-only SA; real HPI is analytical, not publisher series.")
    claim("regional",f"All-transactions HPI Q3 2026 YoY: US {change('USSTHPI',Q3,12):+.1f}%, CA {change('CASTHPI',Q3,12):+.1f}%, TX {change('TXSTHPI',Q3,12):+.1f}%, San Jose MSA {change('ATNHPIUS41940Q',Q3,12):+.1f}%, Austin MSA {change('ATNHPIUS12420Q',Q3,12):+.1f}%.",
        [(s,p) for s in ("USSTHPI","CASTHPI","TXSTHPI","ATNHPIUS41940Q","ATNHPIUS12420Q") for p in (Q3,qprev)],"same-quarter YoY","NSA all-transactions includes refinance appraisals; not level comparisons or national purchase-only index.")
    claim("rent",f"November 2026 occupied rent CPI {change('CUSR0000SEHA',NOV,12):+.1f}% YoY, {pct(at('CUSR0000SEHA',NOV),at('CUSR0000SEHA',base)):+.1f}% since Nov 2019; all-items CPI {change('CPIAUCSL',NOV,12):+.1f}% YoY.",
        [(s,p) for s in ("CUSR0000SEHA","CPIAUCSL") for p in (NOV,prev,base)],"matched monthly index percent change","Rent index measures new and continuing occupied leases, not asking rent.")
    claim("asking_rent","Zillow November 2026 typical asking rent $1,893 (+3.1% YoY); San Jose +9.0%, Austin +1.6%; 40.9% of listings with concessions, vs 39.3% November 2025.",
        [(s,NOV) for s in ("zori_rent","zori_yoy","zori_sj_yoy","zori_austin_yoy","zillow_concessions")]+[("zillow_concessions",prev)],None,"Private listing sample, not actual paid rents; no matched property or causal inference. Metro definitions may differ from FHFA.")
    claim("acs_costs","ACS median gross rent $1,097 in 2019, $1,487 in 2024, $1,557 in 2025; 2025 owner costs $2,163 with mortgage and $703 without mortgage.",
        [("acs_rent",f"{y}-01-01") for y in (2019,2024,2025)]+[(s,"2025-01-01") for s in ("acs_owner_mortgage","acs_owner_no_mortgage")],None,"ACS cross-sectional nominal dollars, no comparable standard 2020 release; different tenure populations.")
    burden_keys=("acs_rent_30_34","acs_rent_35_39","acs_rent_40_49","acs_rent_50plus")
    a24="2024-01-01"; denom=at("acs_rent_total",a24)-at("acs_rent_not_computed",a24)
    burden=100*sum(at(s,a24) for s in burden_keys)/denom
    severe=100*at("acs_rent_50plus",a24)/denom
    claim("rent_burden",f"2024 ACS: {burden:.1f}% of renter households with computable ratio spent at least 30% of income on gross rent; {severe:.1f}% spent 50% or more.",
        [(s,a24) for s in (*burden_keys,"acs_rent_total","acs_rent_not_computed")],"sum 30%+ and 50%+ buckets / total less not computed","2024 distribution, not 2025 or 2026. Survey point estimates; no combined margin of error estimated.")
    aa=affordability[-1];ab=affordability[0]
    claim("affordability",f"Last November PMMS 30-year rate {float(aa['rate_percent']):.2f}% in 2026 vs {float(ab['rate_percent']):.2f}% in 2019. Fixed $400,000 home, 20% down, 30-year P&I rises from ${float(ab['fixed_400k_payment_usd']):,.0f} to ${float(aa['fixed_400k_payment_usd']):,.0f}/month; using new-sale monthly median price, ${float(ab['new_median_payment_usd']):,.0f} to ${float(aa['new_median_payment_usd']):,.0f}.",
        [("pmms_30yr",pmms_dates[y]) for y in (2019,2026)]+[("MSPNHSUS",p) for p in (base,NOV)],"standard 360-month level payment, 80% LTV, monthly rate=quoted annual percentage/1200",
        "Illustrative financing excluding taxes, insurance, PMI, HOA, fees and points. New-home median composition changes. Not actual borrower payments or all-in affordability.")
    claim("permits",f"November 2026 revised permits {at('PERMIT',NOV)/1000:.3f}m annual rate; versus {at('HOUST',NOV)/1000:.3f}m starts and {at('COMPUTSA',NOV)/1000:.3f}m completions. Trailing 12-month averages {rolling('PERMIT',NOV,12)/1000:.3f}, {rolling('HOUST',NOV,12)/1000:.3f}, {rolling('COMPUTSA',NOV,12)/1000:.3f}m respectively.",
        [(s,lag(NOV,i)) for s in ("PERMIT","HOUST","COMPUTSA") for i in range(12)],"arithmetic mean monthly SAAR levels","Permits revised Dec 23; starts and completions Dec 17 estimates. Sampling uncertainty for starts/completions; not counts of homes built in November.")
    claim("sales",f"November 2026 new single-family sales {at('HSN1F',NOV):,.0f}k SAAR ({change('HSN1F',NOV,12):+.1f}% YoY); {at('HNFSEPUSSA',NOV):,.0f}k new homes for sale and {at('MSACSR',NOV):.1f} months supply. Existing sales {at('existing_sales',NOV)/1e6:.2f}m SAAR ({change('existing_sales',NOV,12):+.1f}% YoY), inventory {at('existing_inventory',NOV)/1e6:.2f}m, {at('existing_supply',NOV):.1f} months supply.",
        [(s,p) for s in ("HSN1F","HNFSEPUSSA","MSACSR","existing_sales","existing_inventory","existing_supply") for p in (NOV,prev)],"same-month sales percentage change","New single-family contracts versus existing all-home closings. Supply ratios not additive; inventory seasonal adjustments differ.")
    claim("vacancy",f"Q3 2026 rental vacancy {at('RRVRUSQ156N',Q3):.1f}% vs {at('RRVRUSQ156N',qprev):.1f}% Q3 2025; homeowner vacancy {at('RHVRUSQ156N',Q3):.1f}%; homeownership {at('RHORUSQ156N',Q3):.1f}%. Estimated stock {at('ETOTALUSQ176N',Q3)/1000:.3f}m units, {at('ERNTOCCUSQ176N',Q3)/1000:.3f}m renter-occupied, {at('EOWNOCCUSQ176N',Q3)/1000:.3f}m owner-occupied.",
        [(s,Q3) for s in ("RRVRUSQ156N","RHVRUSQ156N","RHORUSQ156N","ETOTALUSQ176N","ERNTOCCUSQ176N","EOWNOCCUSQ176N")]+[("RRVRUSQ156N",qprev)],None,"Sample estimates; rental/homeowner vacancy rate denominators differ; HVS 2020 collection breaks; not total vacancy fraction.")
    claim("stock_per_resident",f"HVS units per 1,000 BEA residents {1000*at('ETOTALUSQ176N',Q3)/at('POPTHM',SEP):.1f} Q3 2026 vs {1000*at('ETOTALUSQ176N',qb)/at('POPTHM','2019-09-01'):.1f} Q3 2019.",
        [("ETOTALUSQ176N",p) for p in (qb,Q3)]+[("POPTHM",p) for p in ("2019-09-01",SEP)],"HVS housing units / September BEA resident population * 1000","Different surveys and timing; not households per capita or comparable local affordability.")
    oct26="2026-10-01"
    claim("construction_spending",f"October 2026 residential construction spending {at('TLRESCONS',oct26)/1000:.1f}bn annual rate ({change('TLRESCONS',oct26,12):+.1f}% YoY); office {at('TLOFCONS',oct26)/1000:.1f}bn ({change('TLOFCONS',oct26,12):+.1f}%); commercial category {at('TLCOMCONS',oct26)/1000:.1f}bn ({change('TLCOMCONS',oct26,12):+.1f}%).",
        [(s,p) for s in ("TLRESCONS","TLOFCONS","TLCOMCONS") for p in (oct26,lag(oct26,12))],"millions to billions; matched monthly percentage change","Nominal SAAR. Census office category includes data centers; commercial not all CRE.")
    claim("cre",f"November 2026 commercial bank CRE loans ${at('CREACBM027NBOG',NOV)/1000:.2f}tn; Q3 2026 CRE delinquency {at('DRCRELEXFACBS',Q3):.2f}% vs {at('DRCRELEXFACBS',qprev):.2f}% in Q3 2025 and {at('DRCRELEXFACBS',qb):.2f}% Q3 2019. Single-family mortgage delinquency at banks {at('DRSFRMACBS',Q3):.2f}%.",
        [("CREACBM027NBOG",NOV)]+[("DRCRELEXFACBS",p) for p in (Q3,qprev,qb)]+[("DRSFRMACBS",Q3)],None,
        "Balances and delinquency denominators not identical; excludes nonbank, CMBS and other lenders; aggregate masks property-type variation.")
    claim("cre_prices",f"Fed FSR selected CRE real transaction price index {at('cre_real_price',SEP):.2f} in September 2026 vs {at('cre_real_price','2022-09-01'):.2f} in Sep 2022; cap rate {at('cre_cap_rate','2026-08-01'):.2f}% Aug 2026 vs {at('cre_cap_rate','2022-08-01'):.2f}% Aug 2022.",
        [("cre_real_price",p) for p in (SEP,"2022-09-01")]+[("cre_cap_rate",p) for p in ("2026-08-01","2022-08-01")],None,"MSCI via Fed FSR, rounded selected anchors; Aug 2026 cap rate estimated. Aggregate masks property types.")
    claim("utilities",f"Electricity CPI {pct(at('CUSR0000SEHF01',NOV),at('CUSR0000SEHF01',base)):+.1f}% and piped gas CPI {pct(at('CUSR0000SEHF02',NOV),at('CUSR0000SEHF02',base)):+.1f}% vs Nov 2019.",
        [(s,p) for s in ("CUSR0000SEHF01","CUSR0000SEHF02") for p in (NOV,base)],"matched-month change","Unit prices, not utility bills or physical consumption; CH-08 addresses energy supply.")
    write(bundle/"claims.csv",SCHEMAS["claims.csv"],claims);write(bundle/"transforms.csv",SCHEMAS["transforms.csv"],transforms)
    b=validate_bundle(bundle);snapshot=freeze(bundle,out/"snapshots");verify(snapshot)
    draw_charts(out,panel,monthly,quarterly,affordability)
    print(f"{len(b.series)} series; {len(b.observations)} observation/status rows; {len(b.claims)} claims; {len(b.transforms)} transforms")
    print("Validated, frozen, and verified:",snapshot)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
