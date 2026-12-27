"""CH-06: exact frozen price inputs, reused chapter evidence and matched-window metrics."""
from __future__ import annotations

import argparse
import calendar
import csv
import json
import subprocess
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from shutil import copyfile
from statistics import mean
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / "data/processed/v2026.12/CH-06"
sys.path.insert(0, str(ROOT))
from tools import vintage
from charts import draw_charts

RELEASE, TASK = "v2026.12", "CH-06"
NOV, BASE, BASE22 = "2026-11-01", "2019-11-01", "2022-11-01"
BLS, BEA = "U.S. Bureau of Labor Statistics", "U.S. Bureau of Economic Analysis"
RIGHTS = {BLS:"https://www.bls.gov/bls/linksite.htm", BEA:"https://www.bea.gov/help/faq/145"}
ARCHIVES = {
    "Consumer Price Index":"https://www.bls.gov/news.release/archives/cpi_12102026.htm",
    "Producer Price Index":"https://www.bls.gov/news.release/archives/ppi_12152026.htm",
    "U.S. Import and Export Price Indexes":"https://www.bls.gov/news.release/archives/ximpim_12172026.htm",
    "Personal Income and Outlays":"https://www.bea.gov/news/2026/personal-income-and-outlays-november-2026",
}
GAP = "https://www.bls.gov/cpi/additional-resources/2025-federal-government-shutdown-impact-cpi-faq.htm"

def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields.split(",") if isinstance(fields,str) else fields, lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)

def shift(p,n):
    d=date.fromisoformat(p); m=d.year*12+d.month-1+n
    return f"{m//12:04d}-{m%12+1:02d}-01"

def end(p):
    d=date.fromisoformat(p)
    return f"{d.year:04d}-{d.month:02d}-{calendar.monthrange(d.year,d.month)[1]:02d}"

def pct(a,b):
    return (a/b-1)*100 if a is not None and b is not None and b>0 else None

def fmt(v):
    return "" if v is None else f"{v:.6f}"

def parent_rows():
    """Rebuild and verify source packs, copy exact definitions/observations/sources."""
    selection=json.loads((HERE/"shared_series.json").read_text())
    for chapter, codes in selection.items():
        source=ROOT/"research"/RELEASE/chapter
        with tempfile.TemporaryDirectory(prefix="ueo-ch06-parent-") as tmp:
            target=Path(tmp)/chapter
            subprocess.run([sys.executable,str(source/"build.py"),"--out",str(target)],
                           cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
            snapshot=target/"snapshots/staged"/RELEASE/chapter
            vintage.verify(snapshot)
            if (snapshot/"manifest.json").read_bytes()!=(source/"bundle_manifest.json").read_bytes():
                raise ValueError(f"{chapter} parent changed")
            defs=[r for r in read(snapshot/"series.csv") if r["series_id"] in codes]
            obs=[r for r in read(snapshot/"observations.csv") if r["series_id"] in codes]
            src_ids={r["source_id"] for r in obs}
            src=[r for r in read(snapshot/"sources.csv") if r["source_id"] in src_ids]
            pf=[r for r in json.loads((snapshot/"preflight.json").read_text())["series"] if r["series_id"] in codes]
            if {r["series_id"] for r in defs}!=set(codes) or any(r["transform_id"] for r in obs):
                raise ValueError(f"{chapter}: missing or non-atomic shared series")
            yield chapter,defs,obs,src,pf

def build(out):
    out.mkdir(parents=True,exist_ok=False)
    bundle=out/"bundle";bundle.mkdir()
    copyfile(ROOT/"config/runs/v2026.12.json",bundle/"run.json")
    meta=json.loads((HERE/"fred_metadata.json").read_text()); fetched=meta["retrieved_at"]
    definitions={}; observations={}; sources={}; resolved={}; shared={}
    for chapter,ds,os,ss,ps in parent_rows():
        for d in ds:
            sid=d["series_id"]
            if sid in definitions: raise ValueError(f"duplicate shared series {sid}")
            definitions[sid]=d;shared[sid]=chapter
        for r in os: observations[r["observation_id"]]=r
        for r in ss:
            if r["source_id"] in sources and sources[r["source_id"]]!=r: raise ValueError("shared source ID conflict")
            sources[r["source_id"]]=r
        for r in ps:
            copy=dict(r);copy["coverage_note"]+=f" Exact accepted {chapter} bundle reused; original observation/source IDs retained."
            resolved[r["series_id"]]=copy

    def define(sid,concept,publisher,selector,unit,adj,kind,start,finish,url,archive,note):
        definitions[sid]=dict(series_id=sid,definition_version="1",concept=concept,publisher=publisher,
            series_code=selector,frequency="monthly",unit=unit,scale="1",seasonal_adjustment=adj,
            price_basis="not applicable",geography_scope="US",period_type=kind,
            aggregation_rule="Matched monthly levels; do not sum index values or rates",
            revision_policy="Freeze displayed December 2026 vintage; later revisions in new release",
            start_date=start,end_date=finish,comparable_to="",break_note=note)
        resolved[sid]=dict(series_id=sid,definition_version="1",source_key=publisher,selector=selector,
            geographies=["US"],redistribution_status="permitted",
            vintage_strategy="Exact December 2026 displayed source last-update or dated publisher news release",
            coverage_note=note,definition_evidence_url=url,vintage_evidence_url=archive,
            rights_evidence_url=RIGHTS[publisher])

    def add(sid,p,value,status,day,available,url,archive,vintage_name,note):
        d=definitions[sid];srcid=f"ch06_{sid}_{day}_{status}"
        s=dict(source_id=srcid,release_id=RELEASE,publisher=d["publisher"],title=d["concept"],
            series_code=d["series_code"],source_url=url,data_access_url=url,frequency="monthly",
            unit=d["unit"],scale="1",geography="US",seasonal_adjustment=d["seasonal_adjustment"],
            price_basis=d["price_basis"],data_vintage=vintage_name,release_date=day,
            available_at_utc=available,availability_ref=archive,retrieved_at_utc=fetched,
            source_status=status,redistribution_status="permitted",raw_ref=url,sha256="",notes=note)
        if srcid in sources and sources[srcid]!=s: raise ValueError(f"inconsistent source {srcid}")
        sources[srcid]=s
        oid=f"{sid}.{p}"
        if oid in observations: raise ValueError(f"duplicate observation {oid}")
        observations[oid]=dict(observation_id=oid,release_id=RELEASE,series_id=sid,definition_version="1",
            geography_id="US",period_start=p,period_end=end(p),period_type=d["period_type"],
            value=value,unit=d["unit"],scale="1",seasonal_adjustment=d["seasonal_adjustment"],
            price_basis=d["price_basis"],status=status,release_date=day,vintage=vintage_name,
            source_id=srcid,raw_ref=url,transform_id="",notes="Publisher table has no value; preserve missingness." if not value else "")

    rows=read(DATA/"panel.csv"); dates=[r["period_start"] for r in rows]
    if dates!=sorted(set(dates)) or any(shift(a,1)!=b for a,b in zip(dates,dates[1:])):
        raise ValueError("price panel dates must be consecutive")
    if set(rows[0])!={"period_start",*meta["fred"]}: raise ValueError("metadata/panel disagreement")
    for sid,m in meta["fred"].items():
        publisher=m["Source"]; adj="NSA" if m["Seasonal Adjustment"].startswith("Not") else "SA"
        release=m["Release"]; url=f"https://fred.stlouisfed.org/data/{sid}"
        archive=next((v for k,v in ARCHIVES.items() if k in release),None)
        if archive is None: raise ValueError(f"Unknown release {release}")
        first,last=m["Date Range"].split(" to ")
        stamp=datetime.strptime(m["Last Updated"].rsplit(" ",1)[0],"%Y-%m-%d %I:%M %p").replace(tzinfo=ZoneInfo("America/Chicago"))
        day=stamp.date().isoformat(); available=stamp.astimezone(timezone.utc).isoformat()
        note=("Monthly BLS CPI-U price index, U.S. city average; SA series can be revised and are not identical to official NSA 12-month rates; October 2025 gaps retained."
              if "Consumer Price Index" in release else
              "BEA chain-type PCE price index, not the CPI basket; December 23 displayed vintage and recent estimates subject to revision."
              if publisher==BEA else
              "BLS PPI final demand measures prices received by domestic producers; revision window and different scope/adjustment from CPI."
              if "Producer Price" in release else
              "BLS import/export price index, not tariff-inclusive landed cost or trade dollar value; recent months subject to revision.")
        define(sid,m["Title"],publisher,sid,m["Units"],adj,"index",max(first,dates[0]),end(last),url,archive,note)
        for r in rows:
            p=r["period_start"];value=r[sid]
            if p>last or p<first: continue
            if not value and p!="2025-10-01": raise ValueError(f"unexplained missing {sid} {p}")
            recent=(publisher==BEA and p>=shift(last,-4)) or ("Producer Price" in release and p>=shift(last,-3)) or ("Import and Export" in release and p>=shift(last,-2))
            status="unavailable" if not value else "preliminary" if recent else "observed"
            add(sid,p,value,status,day,available,url,url,day+" publication/display vintage",note)

    for r in read(HERE/"release_points.csv"):
        sid=r["series_id"]; publisher={"BLS":BLS,"BEA":BEA}[r["publisher"]];url=r["source_url"]
        note="Published 12-month percentage change; single November 2026 release point, not a historical level."
        define(sid,r["concept"],publisher,r["selector"],"percent",r["adjustment"],"rate",NOV,end(NOV),url,url,note)
        day=r["release_date"]
        available=datetime.fromisoformat(day+"T08:30:00").replace(tzinfo=ZoneInfo("America/New_York")).astimezone(timezone.utc).isoformat()
        add(sid,NOV,r["value"],r["status"],day,available,url,url,day+" dated news release",note)

    # One geography per selected definition. Use exact observation IDs rather than
    # reconstructing source-vintage identities from a date-only wide panel.
    ix={(r["series_id"],r["period_start"]):r for r in observations.values()}
    if len(ix)!=len(observations): raise ValueError("unexpected overlapping geography or definition")
    def v(s,p):
        r=ix.get((s,p));return float(r["value"]) if r and r["value"] else None
    def change(s,p,base): return pct(v(s,p),v(s,base))
    # Independent release-table checks: match only equivalent series/adjustments.
    for level_id, point_id in [("CPIAUCNS","cpi_u_yoy_release"),("PCEPI","pce_head_yoy_release"),
                               ("PCEPILFE","pce_core_yoy_release"),("IR","import_all_yoy_release")]:
        calculated=change(level_id,NOV,"2025-11-01")
        published=v(point_id,NOV)
        if calculated is None or abs(calculated-published)>0.050001:
            raise ValueError(f"dated release mismatch: {level_id} calculated {calculated}, published {published}")
    def relative(p):
        w,c,wb,cb=(v("CES0500000003",p),v("CPIAUCSL",p),v("CES0500000003",BASE),v("CPIAUCSL",BASE))
        return 100*(w/c)/(wb/cb) if all(x is not None and x>0 for x in (w,c,wb,cb)) else None
    # Recomputed hourly proxy must match CH-03's accepted published convenience table.
    for row in read(ROOT/"data/processed"/RELEASE/"CH-03"/"derived_monthly.csv"):
        expected=row["real_hourly_2019nov100"]
        actual=relative(row["period_start"])
        if (not expected)!=(actual is None) or (expected and abs(float(expected)-actual)>0.00050001):
            raise ValueError(f"CH-03 hourly proxy mismatch at {row['period_start']}")
    price_sids=[s for s,d in definitions.items() if d["frequency"]=="monthly" and d["period_type"]=="index"]
    series_for_trajectory=price_sids+["CES0500000003","A229RX0"]
    panel={s:{p:v(s,p) for p in dates} for s in series_for_trajectory}
    panel["real_hourly_2019nov100"]={p:relative(p) for p in dates}

    # These tables are explicitly derived convenience views. For exact lineage,
    # the series/date pair joins to observations; the wage ratio uses AHE and CPI.
    derived=[]
    for s in series_for_trajectory:
        d=definitions[s]
        for p in dates:
            cur=v(s,p); prev=v(s,shift(p,-3))
            rate3=100*((cur/prev)**4-1) if d["seasonal_adjustment"] in ("SA","SAAR") and cur is not None and prev and all(v(s,shift(p,-i)) is not None for i in range(4)) else None
            derived.append(dict(series_id=s,period_start=p,level=fmt(cur),mom_pct=fmt(change(s,p,shift(p,-1))) if d["seasonal_adjustment"] in ("SA","SAAR") else "",
                yoy_pct=fmt(change(s,p,shift(p,-12))),index_nov2019_100=fmt(100+change(s,p,BASE)) if change(s,p,BASE) is not None else "",
                index_nov2022_100=fmt(100+change(s,p,BASE22)) if change(s,p,BASE22) is not None else "",
                three_month_annualized_pct=fmt(rate3),status=ix.get((s,p),{}).get("status","unavailable")))
    write(out/"derived_monthly.csv","series_id,period_start,level,mom_pct,yoy_pct,index_nov2019_100,index_nov2022_100,three_month_annualized_pct,status",derived)
    # Real hourly earnings proxy follows CH-03's exact formula and anchor.
    wage=[dict(period_start=p,nominal_ahe_usd=fmt(v("CES0500000003",p)),cpi_u_sa=fmt(v("CPIAUCSL",p)),real_hourly_2019nov100=fmt(relative(p)),
               real_hourly_yoy_pct=fmt(pct(relative(p),relative(shift(p,-12))))) for p in dates]
    write(out/"wages.csv","period_start,nominal_ahe_usd,cpi_u_sa,real_hourly_2019nov100,real_hourly_yoy_pct",wage)

    # ECI is a fixed-composition wage-cost measure, not an hourly earnings level.
    # Match to quarterly mean CPI only when all three months exist.
    def quarter_cpi(p):
        values=[v("CPIAUCSL",shift(p,i)) for i in range(3)]
        return mean(values) if all(x is not None for x in values) else None
    quarters=sorted(r["period_start"] for r in observations.values() if r["series_id"]=="ECIWAG")
    qbase="2019-07-01"
    def eci_real(p):
        a,c,ab,cb=v("ECIWAG",p),quarter_cpi(p),v("ECIWAG",qbase),quarter_cpi(qbase)
        return 100*(a/c)/(ab/cb) if all(x is not None and x>0 for x in (a,c,ab,cb)) else None
    qrows=[dict(period_start=p,eci_wages=fmt(v("ECIWAG",p)),mean_cpi=fmt(quarter_cpi(p)),
                real_eci_2019q3_100=fmt(eci_real(p)),real_eci_yoy_pct=fmt(pct(eci_real(p),eci_real(shift(p,-12))))) for p in quarters]
    write(out/"wage_quarterly.csv",list(qrows[0]),qrows)
    trajectory=[]
    for s in series_for_trajectory+["real_hourly_2019nov100"]:
        f=relative if s=="real_hourly_2019nov100" else lambda p:v(s,p)
        r=dict(series_id=s,unit="index November 2019=100" if s=="real_hourly_2019nov100" else definitions[s]["unit"],
               adjustment="SA" if s=="real_hourly_2019nov100" else definitions[s]["seasonal_adjustment"])
        for y in range(2019,2027):r[f"nov_{y}"]=fmt(f(f"{y}-11-01"))
        old,new=f("2010-11-01"),f(BASE)
        r.update(pre2019_nov_cagr_pct=fmt(100*((new/old)**(1/9)-1)) if old and new else "",
                 yoy_2026_pct=fmt(pct(f(NOV),f("2025-11-01"))),change_from_nov2022_pct=fmt(pct(f(NOV),f(BASE22))),
                 change_from_nov2019_pct=fmt(pct(f(NOV),f(BASE))))
        trajectory.append(r)
    write(out/"rolling_trajectory.csv",list(trajectory[0]),trajectory)

    categories=["ce_housing","ce_food","ce_transport","ce_health"]
    ce=[]
    for y in range(2019,2026):
        p=f"{y}-01-01";total=v("ce_spending",p)
        for sid in categories+["ce_utilities","ce_rented","ce_health_ins"]:
            val=v(sid,p)
            ce.append(dict(year=y,series_id=sid,usd_consumer_unit_year=fmt(val),share_pct=fmt(100*val/total) if val is not None else "",
                           total_expenditure_usd=fmt(total),nested="yes" if sid not in categories else "no"))
    write(out/"annual_ce.csv",list(ce[0]),ce)

    claims=[];transforms=[]
    def claim(cid,txt,pairs,scope,uncertainty,method=None):
        os=[ix[s,p] for s,p in dict.fromkeys(pairs)]
        oids=[o["observation_id"] for o in os];src=sorted({o["source_id"] for o in os})
        tid=""
        if method:
            tid="ch06_"+cid
            transforms.append(dict(transform_id=tid,method=method,version="1",code_ref="research/v2026.12/CH-06/build.py",
                parent_observation_ids=";".join(oids),parameters_json=json.dumps({"base":BASE,"base_2022":BASE22,"latest":NOV},sort_keys=True),notes="Matched periods; no imputation."))
        claims.append(dict(claim_id="CH06_"+cid,release_id=RELEASE,task_id=TASK,claim_text=txt,evidence_type="derived" if method else "observed",
            observation_ids=";".join(oids),source_ids=";".join(src),transform_id=tid,scope=scope,uncertainty=uncertainty,review_status="pending",review_note="Author validation only; independent review pending."))
    def level_pairs(sids,periods=(BASE,BASE22,NOV)): return [(s,p) for s in sids for p in periods]
    claim("rates","November 2026 published 12-month rates: CPI-U 3.7%, core CPI-U 2.9%, PCE prices 3.8%, core PCE 3.4%.",
          [(s,NOV) for s in ("cpi_u_yoy_release","cpi_core_yoy_release","pce_head_yoy_release","pce_core_yoy_release")],"US November 2026","CPI and PCE have different weights and boundaries; PCE preliminary.")
    claim("cpi_level",f"CPI-U SA was {change('CPIAUCSL',NOV,BASE):.1f}% above November 2019 and {change('CPIAUCSL',NOV,BASE22):.1f}% above November 2022; November 2026 monthly change {change('CPIAUCSL',NOV,shift(NOV,-1)):+.1f}%.",
          level_pairs(["CPIAUCSL"])+[("CPIAUCSL",shift(NOV,-1))],"US city average, SA","Price level not the rate of inflation nor each household's costs.","100*(later/earlier-1)")
    claim("essentials",f"From November 2019 to November 2026, SA grocery prices rose {change('CUSR0000SAF11',NOV,BASE):.1f}%, shelter {change('CUSR0000SAH1',NOV,BASE):.1f}%, electricity {change('CUSR0000SEHF01',NOV,BASE):.1f}% and medical care {change('CPIMEDSL',NOV,BASE):.1f}%.",
          level_pairs(["CUSR0000SAF11","CUSR0000SAH1","CUSR0000SEHF01","CPIMEDSL"],(BASE,NOV)),"US city average","Separate category indexes; not additive; no individual household basket.","100*(later/earlier-1)")
    claim("energy","November 2026 unadjusted 12-month CPI changes: gasoline 22.2%, electricity 3.7%, piped utility gas 3.5%; energy 13.9%.",
          [(s,NOV) for s in ("cpi_gasoline_yoy_release","cpi_electricity_yoy_release","cpi_utility_gas_yoy_release","cpi_energy_yoy_release")],"US city average","Nested categories; energy indexes are prices, not consumption.")
    claim("wages",f"Private average hourly earnings rose {change('CES0500000003',NOV,BASE):.1f}% since November 2019; CPI-adjusted proxy rose {relative(NOV)-100:.1f}% (2019=100) but changed {pct(relative(NOV),relative('2025-11-01')):+.1f}% year over year.",
          level_pairs(["CES0500000003","CPIAUCSL"],(BASE,"2025-11-01",NOV)),"US private nonfarm payroll employees","Average wage reflects worker mix, not a fixed worker or median; excludes taxes and benefits.","100*(AHE/CPI)/(base AHE/base CPI)")
    p="2025-01-01";tot=v("ce_spending",p);combined=sum(v(s,p) for s in categories)
    qlatest=quarters[-1]
    claim("eci",f"Real ECI wage-cost proxy was {eci_real(qlatest)-100:+.1f}% in 2026 Q3 versus 2019 Q3, using the complete quarterly mean CPI.",
          [("ECIWAG",qbase),("ECIWAG",qlatest)]+[("CPIAUCSL",shift(p,i)) for p in (qbase,qlatest) for i in range(3)],
          "Private-industry wages and salaries index, quarterly","Fixed-composition wage-cost measure; not the same universe or concept as private hourly earnings; CPI deflation is approximate.",
          "100*(ECI/quarter mean CPI)/(base ECI/base quarter mean CPI)")
    claim("budget",f"Food, housing, transportation and healthcare together represented {100*combined/tot:.1f}% of 2025 mean consumer-unit expenditures; housing alone {100*v('ce_housing',p)/tot:.1f}%.",
          [("ce_spending",p)]+[(s,p) for s in categories],"CE annual all consumer units","Ratio of survey means, not average household-specific share; categories are mutually exclusive; housing includes utility/rent subcategories.","100*sum(category means)/mean total")
    claim("upstream","Published November 2026 12-month upstream rates: final-demand PPI 5.7%; all import prices 9.7%; fuel imports 46.9%; nonfuel imports 6.8%.",
          [(s,NOV) for s in ("ppi_final_yoy_release","import_all_yoy_release","import_fuel_yoy_release","import_nonfuel_yoy_release")],"US price indexes","Latest preliminary; import prices exclude duties and are not landed costs; no causal inference.")
    claim("goods_services",f"BEA PCE goods prices grew {change('DGDSRG3M086SBEA',NOV,'2025-11-01'):.1f}% YoY, versus {change('DSERRG3M086SBEA',NOV,'2025-11-01'):.1f}% for services; cumulative gains since November 2019 were {change('DGDSRG3M086SBEA',NOV,BASE):.1f}% and {change('DSERRG3M086SBEA',NOV,BASE):.1f}%, respectively.",
          level_pairs(["DGDSRG3M086SBEA","DSERRG3M086SBEA"],(BASE,"2025-11-01",NOV)),"US PCE chain-type prices","SA December 23 release vintage; component growth rates are not additive.","100*(later/earlier-1)")
    claim("real_income",f"BEA real disposable personal income per capita was {change('A229RX0',NOV,BASE):+.1f}% versus November 2019, and {change('A229RX0',NOV,BASE22):+.1f}% versus November 2022.",
          level_pairs(["A229RX0"]),"US per person SAAR","Mean income, not median or a particular household; preliminary.","100*(later/earlier-1)")

    for name,records in [("series.csv",definitions.values()),("sources.csv",sources.values()),("observations.csv",observations.values()),("claims.csv",claims),("transforms.csv",transforms)]:
        write(bundle/name,vintage.SCHEMAS[name],records)
    (bundle/"preflight.json").write_text(json.dumps(dict(schema_version=1,release_id=RELEASE,chapter=TASK,mode="real",
        approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/9",series=list(resolved.values())),indent=2)+"\n",encoding="utf-8")
    draw_charts(out,panel,ce,qrows,{s:v(s,NOV) for s in definitions if s.endswith("_release")})
    b=vintage.validate_bundle(bundle); snapshot=vintage.freeze(bundle,out/"snapshots");vintage.verify(snapshot)
    print("Dated release spot-checks: NSA CPI-U, PCE headline/core, import prices agree within published rounding. CH-03 real hourly proxy agrees at every month.")
    print(f"{len(definitions)} definitions; {len(observations)} observations/status; {len(claims)} claims; {len(shared)} reused series")
    print(f"Validated, frozen and verified: {snapshot}")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
