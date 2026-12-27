"""Rebuild CH-11 from frozen publisher facts; no live network or future data."""
from __future__ import annotations
import argparse
import csv
import json
import subprocess
import sys
import tempfile
from collections import defaultdict
from datetime import date, datetime, time, timezone
from pathlib import Path
from shutil import copyfile
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RELEASE, TASK = "v2026.12", "CH-11"
sys.path.insert(0, str(ROOT))
from tools import vintage
from charts import draw_charts


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields.split(",") if isinstance(fields,str) else fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def parent_rows():
    for chapter, codes in json.loads((HERE/"shared_series.json").read_text()).items():
        source = ROOT/"research"/RELEASE/chapter
        with tempfile.TemporaryDirectory(prefix="ueo-ch11-parent-") as tmp:
            target = Path(tmp)/chapter
            subprocess.run([sys.executable,str(source/"build.py"),"--out",str(target)],
                           cwd=ROOT, stdout=subprocess.DEVNULL,check=True)
            snapshot = target/"snapshots/staged"/RELEASE/chapter
            vintage.verify(snapshot)
            if (snapshot/"manifest.json").read_bytes() != (source/"bundle_manifest.json").read_bytes():
                raise ValueError(f"{chapter} parent changed")
            defs = [r for r in read(snapshot/"series.csv") if r["series_id"] in codes]
            obs = [r for r in read(snapshot/"observations.csv") if r["series_id"] in codes]
            src_ids = {r["source_id"] for r in obs}
            src = [r for r in read(snapshot/"sources.csv") if r["source_id"] in src_ids]
            pf = [r for r in json.loads((snapshot/"preflight.json").read_text())["series"] if r["series_id"] in codes]
            if {r["series_id"] for r in defs} != set(codes) or any(r["transform_id"] for r in obs):
                raise ValueError(f"{chapter}: missing or non-atomic shared series")
            yield chapter, defs, obs, src, pf


def pct(a,b):
    return 100 * (a/b - 1) if b else None


def fmt(x):
    return "" if x is None else f"{x:.6f}"


def build(out):
    out.mkdir(parents=True,exist_ok=False)
    bundle=out/"bundle"; bundle.mkdir()
    copyfile(ROOT/"config/runs/v2026.12.json",bundle/"run.json")
    definitions,observations,sources,resolved={},{},{},{}
    for chapter,defs,obs,src,pf in parent_rows():
        for d in defs:
            definitions[d["series_id"]]=d
        for r in obs:
            observations[r["observation_id"]]=r
        for s in src:
            if s["source_id"] in sources and sources[s["source_id"]]!=s:
                raise ValueError("parent source conflict")
            sources[s["source_id"]]=s
        for r in pf:
            r["coverage_note"]+=f" Exact accepted {chapter} definition and observation IDs retained."
            resolved[r["series_id"]]=r

    meta=json.loads((HERE/"definitions.json").read_text())
    groups=defaultdict(list)
    for r in read(HERE/"points.csv"):
        groups[r["series_id"]].append(r)
    if set(groups)!=set(meta["series"]):
        raise ValueError("definition/point inventory mismatch")
    for sid,m in meta["series"].items():
        rs=groups[sid]
        geos=sorted({r["geography_id"] for r in rs})
        rule={"flow":"Sum complete non-overlapping periods only; match window lengths",
              "rate":"Matched levels; weighted prices where appropriate; do not sum",
              "stock":"Matched displayed stock or period average; never sum across dates",
              "flow_rate":"Matched period average rates; never sum", "index":"Matched index levels; never sum","duration":"Compare dated durations; never sum"}[m["period_type"]]
        note=m["note"]
        d=dict(series_id=sid,definition_version="1",concept=m["concept"],publisher=m["publisher"],
               series_code=m["selector"],frequency=m["frequency"],unit=m["unit"],scale=str(m["scale"]),
               seasonal_adjustment=m["seasonal_adjustment"],price_basis=m["price_basis"],geography_scope=m["geography_scope"],
               period_type=m["period_type"],aggregation_rule=rule,
               revision_policy="Freeze displayed vintage; preserve and compare later revisions separately",
               start_date=min(r["period_start"] for r in rs),end_date=max(r["period_end"] for r in rs),
               comparable_to="",break_note=note)
        definitions[sid]=d
        resolved[sid]=dict(series_id=sid,definition_version="1",source_key=m["publisher"],selector=m["selector"],
                geographies=geos,redistribution_status=m["redistribution_status"],
                vintage_strategy="Dated publisher display; frozen numeric facts, no external raw PDF or page",
                coverage_note=note,definition_evidence_url=m["url"],vintage_evidence_url=m["url"],rights_evidence_url=m["rights_url"])
        for r in rs:
            geo,start,end,status=(r[k] for k in ("geography_id","period_start","period_end","status"))
            release=r["release_date"] or m["release_date"]
            url=r["source_url"] or m["url"]
            available=m["available_at_utc"] or datetime.combine(date.fromisoformat(release),time(23,59,59),ZoneInfo("America/New_York")).astimezone(timezone.utc).isoformat()
            import hashlib
            key=hashlib.sha256(url.encode()).hexdigest()[:10]
            srcid=f"ch11_{sid}_{geo}_{status}_{release}_{key}";oid=f"{sid}.{geo}.{start}.{end}"
            s=dict(source_id=srcid,release_id=RELEASE,publisher=d["publisher"],title=d["concept"],
                series_code=d["series_code"],source_url=url,data_access_url=url,frequency=d["frequency"],
                unit=d["unit"],scale=d["scale"],geography=geo,seasonal_adjustment=d["seasonal_adjustment"],
                price_basis=d["price_basis"],data_vintage=release+" displayed",release_date=release,
                available_at_utc=available,availability_ref=url,retrieved_at_utc=meta["retrieved_at"],
                source_status=status,redistribution_status=m["redistribution_status"],raw_ref=url,sha256="",notes=note)
            if srcid in sources and sources[srcid]!=s:raise ValueError(f"source conflict {srcid}")
            if oid in observations:raise ValueError(f"duplicate observation {oid}")
            sources[srcid]=s
            observations[oid]=dict(observation_id=oid,release_id=RELEASE,series_id=sid,definition_version="1",
                geography_id=geo,period_start=start,period_end=end,period_type=d["period_type"],value=r["value"],
                unit=d["unit"],scale=d["scale"],seasonal_adjustment=d["seasonal_adjustment"],price_basis=d["price_basis"],
                status=status,release_date=release,vintage=s["data_vintage"],source_id=srcid,raw_ref=s["raw_ref"],
                transform_id="",notes=r["notes"])

    ix={(r["series_id"],r["geography_id"],r["period_start"],r["period_end"]):r for r in observations.values()}
    by=defaultdict(list)
    for r in observations.values():
        by[r["series_id"],r["geography_id"]].append(r)
    def get(s,start,end=None,geo="US"):
        if end is not None:return ix[s,geo,start,end]
        return next(r for r in by[s,geo] if r["period_start"]==start)
    def val(s,start,end=None,geo="US"):return float(get(s,start,end,geo)["value"])
    def ids(*rs):return [r["observation_id"] for r in rs]
    def optional(s,p):
        return next((r for r in by[s,"US"] if r["period_start"]==p and r["value"]),None)
    def v(s,p):
        r=optional(s,p)
        return float(r["value"]) if r else None
    years=list(range(2019,2027))
    fiscal=[f"{y-1}-10-01" for y in years]
    ytd=[f"{y-1}-10-01" for y in range(2023,2028)]
    quarters=[f"{y}-{m:02d}-01" for y in range(2019,2027) for m in (1,4,7,10) if f"{y}-{m:02d}-01"<="2026-07-01"]
    trajectory=[]
    # Keep all chapter facts and accepted parents in the relevant window; status and exact periods retained.
    for sid,d in sorted(definitions.items()):
        for r in sorted(by[sid,"US"],key=lambda r:r["period_start"]):
            if r["period_end"]<"2019-01-01":continue
            trajectory.append(dict(series_id=sid,period_start=r["period_start"],period_end=r["period_end"],value=r["value"],unit=d["unit"],seasonal_adjustment=d["seasonal_adjustment"],status=r["status"],observation_id=r["observation_id"]))
    write(out/"rolling_trajectory.csv",list(trajectory[0]),trajectory)
    derived=[]
    def calc(code,p,end,rs,operation,unit,method):
        if any(r is None or r["value"]=="" or r["status"] not in vintage.MEASURED for r in rs):return
        z=operation(*[float(r["value"]) for r in rs])
        derived.append(dict(indicator=code,period_start=p,period_end=end,value=fmt(z),unit=unit,method=method,observation_ids=";".join(ids(*rs))))
    for y,p in zip(years,fiscal):
        end=f"{y}-09-30"
        rec,sp,intt=[get("mts_fy_"+s,p) for s in ("receipts","outlays","interest")]
        dp=[get("gdp_nominal",q) for q in (p,f"{y}-01-01",f"{y}-04-01",f"{y}-07-01")]
        calc("fy_deficit",p,end,[sp,rec],lambda s,r:s-r,"USD million","MTS original September outlays less receipts; positive deficit")
        calc("fy_primary_deficit",p,end,[sp,rec,intt],lambda s,r,i:s-r-i,"USD million","Outlays less receipts less net interest")
        calc("fy_nominal_gdp",p,end,dp,lambda *g:sum(g)/4,"billion USD","Mean of four accepted CH-01 nominal GDP SAAR quarters; matched federal FY")
        for k,r in [("receipts",rec),("outlays",sp),("interest",intt)]:
            calc("fy_"+k+"_gdp",p,end,[r,*dp],lambda a,*g:100*a/(1000*sum(g)/4),"percent","Nominal fiscal-year flow divided by matched fiscal-year GDP")
        calc("fy_deficit_gdp",p,end,[sp,rec,*dp],lambda s,r,*g:100*(s-r)/(1000*sum(g)/4),"percent","Deficit / mean four-quarter GDP SAAR")
        calc("fy_primary_deficit_gdp",p,end,[sp,rec,intt,*dp],lambda s,r,i,*g:100*(s-r-i)/(1000*sum(g)/4),"percent","Primary deficit / mean four-quarter GDP SAAR")
        for k in ("public","gross"):
            calc("fy_debt_"+k+"_gdp",p,end,[get("mts_debt_"+k,end),*dp],lambda a,*g:100*a/(1000*sum(g)/4),"percent","FY-end Treasury debt stock / matched FY GDP")
        calc("fy_interest_receipts",p,end,[intt,rec],lambda i,r:100*i/r,"percent","Net interest / receipts")
        calc("fy_interest_outlays",p,end,[intt,sp],lambda i,s:100*i/s,"percent","Net interest / outlays")
        calc("fy_customs_receipts",p,end,[get("customs_cash_fy",p),rec],lambda c,r:100*c/r,"percent","Exact CH-09 customs / MTS receipts; same FY, potentially different vintage")
        calc("fy_ss_medicare_health_interest_share",p,end,[get("mts_fy_"+k,p) for k in ("social_security","medicare","health","interest","outlays")],lambda a,b,c,i,s:100*(a+b+c+i)/s,"percent","Selected mutually exclusive MTS spending functions / net outlays")
    for p in ytd:
        end=p[:4]+"-11-30"
        s,r,i=[get("mts_octnov_"+k,p) for k in ("outlays","receipts","interest")]
        calc("octnov_deficit",p,end,[s,r],lambda a,b:a-b,"USD million","Same two-month outlays less receipts")
        calc("octnov_primary_deficit",p,end,[s,r,i],lambda a,b,c:a-b-c,"USD million","Same two-month deficit less net interest")
        months=[p,p[:4]+"-11-01"]
        cs=[optional("customs_cash_monthly",m) for m in months]
        calc("octnov_customs",p,end,cs,lambda a,b:a+b,"USD million","Sum accepted CH-09 two monthly net customs receipts")
    p=fiscal[-1];end="2026-09-30"
    calc("fy_revised_deficit",p,end,[get("mts_fy_revised_"+k,p) for k in ("outlays","receipts")],lambda a,b:a-b,"USD million","November 2026 revised FY2026 outlays less receipts")
    for r in by["mts_monthly_receipts","US"]:
        p=r["period_start"];end=r["period_end"]
        calc("monthly_deficit",p,end,[get("mts_monthly_outlays",p),r],lambda a,b:a-b,"USD million","Monthly revised MTS outlays less receipts")
    for p in ("2024-11-30","2025-11-30","2026-11-30"):
        calc("marketable_bill_share",p,p,[get("mspd_public_"+k,p) for k in ("bills","marketable")],lambda a,b:100*a/b,"percent","Public-held bill stock / public-held marketable stock; not maturity distribution")
    for p in quarters:
        end=optional("sl_current_exp",p)["period_end"]
        calc("sl_current_receipts_derived",p,end,[optional("sl_current_exp",p),optional("sl_net_saving",p)],lambda a,b:a+b,"billion USD","NIPA current expenditures + net saving; SAAR; December 23 vintage")
        calc("sl_grant_share_current_receipts",p,end,[optional("sl_federal_grants",p),optional("sl_current_receipts",p)],lambda a,b:100*a/b,"percent","Federal grants / state-local NIPA current receipts; latest matched anchors")
    p="2024-10-01"
    calc("fy25_aid_disbursements_outlays",p,"2025-09-30",[get("aid_disbursement_nominal",p),get("mts_fy_outlays",p)],lambda a,b:100*a/(1e6*b),"percent","Nominal FY25 assistance disbursements / federal total net outlays; scale comparison, not accounting reconciliation")
    write(out/"derived_indicators.csv",list(derived[0]),derived)
    dx={(r["indicator"],r["period_start"]):r for r in derived}
    def dv(s,p):return float(dx[s,p]["value"])
    def dp(s,p):return dx[s,p]["observation_ids"].split(";")
    claims=[];transforms=[]
    def claim(cid,txt,parents,scope,uncertainty,method=None,status=None):
        parents=list(dict.fromkeys(parents));src=sorted({observations[i]["source_id"] for i in parents});tid=""
        if method:
            tid="ch11_"+cid
            transforms.append(dict(transform_id=tid,method=method,version="1",code_ref="research/v2026.12/CH-11/build.py",parent_observation_ids=";".join(parents),parameters_json="{}",notes="Matched periods and denominators; source vintages retained."))
        claims.append(dict(claim_id="CH11_"+cid,release_id=RELEASE,task_id=TASK,claim_text=txt,evidence_type=status or ("derived" if method else "observed"),observation_ids=";".join(parents),source_ids=";".join(src),transform_id=tid,scope=scope,uncertainty=uncertainty,review_status="pending",review_note="Author source/computation review; maintainer review pending."))
    def pp(ss,ps):return ids(*(get(s,p) for s in ss for p in ps))
    a,b=fiscal[-2:]
    claim("fiscal",f"FY2026 original September receipts ${v('mts_fy_receipts',b)/1e6:.3f}T and outlays ${v('mts_fy_outlays',b)/1e6:.3f}T imply deficit ${dv('fy_deficit',b)/1e6:.3f}T versus ${dv('fy_deficit',a)/1e6:.3f}T in FY2025; November revised FY2026 deficit ${dv('fy_revised_deficit',b)/1e6:.3f}T.",dp("fy_deficit",a)+dp("fy_deficit",b)+dp("fy_revised_deficit",b),"Unified federal FY, September and subsequent November prints","Original/vintage revisions are separate, not a change in spending after fiscal-year end.","Outlays less receipts; USD million to trillion")
    claim("burden",f"FY2026 deficit was {dv('fy_deficit_gdp',b):.2f}% of matched fiscal-year GDP; primary deficit {dv('fy_primary_deficit_gdp',b):.2f}%; net interest ${v('mts_fy_interest',b)/1e6:.3f}T or {dv('fy_interest_receipts',b):.1f}% of receipts, versus {dv('fy_interest_receipts',fiscal[0]):.1f}% in FY2019.",sum((dp(k,b) for k in ("fy_deficit_gdp","fy_primary_deficit_gdp","fy_interest_receipts")),[])+dp("fy_interest_receipts",fiscal[0]),"Federal budget, matched CH-01 GDP","Current-vintage GDP with original fiscal print; differs from CBO GDP vintage. Net interest not gross debt interest.","Matched ratios")
    claim("composition",f"FY2026 Social Security, Medicare, Health and net interest totaled {dv('fy_ss_medicare_health_interest_share',b):.1f}% of net outlays; individual income tax receipts rose {pct(v('mts_fy_individual_tax',b),v('mts_fy_individual_tax',a)):.1f}% while corporation income tax fell {abs(pct(v('mts_fy_corporate_tax',b),v('mts_fy_corporate_tax',a))):.1f}%. Customs were {dv('fy_customs_receipts',b):.2f}% of receipts versus {dv('fy_customs_receipts',a):.2f}% FY2025.",dp("fy_ss_medicare_health_interest_share",b)+pp(["mts_fy_individual_tax","mts_fy_corporate_tax"],[a,b])+dp("fy_customs_receipts",a)+dp("fy_customs_receipts",b),"Federal budget functions and source categories","Selected categories not all spending; net outlays denominator; customs reused exactly from CH-09.","Shares and matched FY growth")
    claim("debt",f"FY2026 September Treasury securities outstanding ${v('mts_debt_gross','2026-09-30')/1e6:.3f}T, including publicly held ${v('mts_debt_public','2026-09-30')/1e6:.3f}T ({dv('fy_debt_public_gdp',b):.1f}% of matched FY GDP); November MSPD gross ${v('mts_debt_gross','2026-11-30')/1e6:.3f}T and public-held ${v('mts_debt_public','2026-11-30')/1e6:.3f}T.",pp(["mts_debt_gross","mts_debt_public"],["2026-09-30","2026-11-30"])+dp("fy_debt_public_gdp",b),"Treasury securities under general financing authorities; end-date stocks","MSPD used for November due to anomalous MTS component; exclude agency debt. Debt stock change not deficit.","USD million to trillion and FY debt/GDP")
    prev,now=ytd[-2:]
    claim("ytd",f"FY2027 Oct–Nov deficit ${dv('octnov_deficit',now)/1000:.1f}B versus ${dv('octnov_deficit',prev)/1000:.1f}B in same FY2026 window. Receipts ${v('mts_octnov_receipts',now)/1000:.1f}B; outlays ${v('mts_octnov_outlays',now)/1000:.1f}B; net interest ${v('mts_octnov_interest',now)/1000:.1f}B versus ${v('mts_octnov_interest',prev)/1000:.1f}B. Customs ${dv('octnov_customs',now)/1000:.1f}B.",dp("octnov_deficit",now)+dp("octnov_deficit",prev)+pp(["mts_octnov_interest"],[prev,now])+dp("octnov_customs",now),"Matched two-month federal fiscal windows, same Nov 2026 vintage","Payment timing, accounting revisions, seasonality; not full-year run rate.","Outlays minus receipts; customs monthly sum")
    claim("refinancing",f"Public-held marketable bill share rose from {dv('marketable_bill_share','2025-11-30'):.1f}% to {dv('marketable_bill_share','2026-11-30'):.1f}%. Treasury weighted average maturity was {v('treasury_wam','2026-11-02'):.1f} months; average marketable interest rate {v('treasury_avg_rate_marketable','2026-11-01'):.3f}% in November, versus accepted CH-10 10-year market yield {v('GS10','2026-11-01'):.2f}%.",dp("marketable_bill_share","2025-11-30")+dp("marketable_bill_share","2026-11-30")+pp(["treasury_wam"],["2026-11-02"])+pp(["treasury_avg_rate_marketable","GS10"],["2026-11-01"]),"MSPD public-held stock, TBAC maturity, Treasury average interest and H.15 market yield","Different rate concepts and debt universes; no direct forecast of future servicing costs.","Bill share")
    q="2026-07-01";q0="2025-07-01"
    claim("state_local",f"Q3 2026 NIPA state/local current receipts ${v('sl_current_receipts',q)/1000:.3f}T SAAR and expenditures ${v('sl_current_exp',q)/1000:.3f}T; net saving −${abs(v('sl_net_saving',q)):.1f}B versus −${abs(v('sl_net_saving',q0)):.1f}B. Federal grants {dv('sl_grant_share_current_receipts',q):.1f}% of current receipts; net borrowing ${abs(v('sl_net_borrowing',q)):.1f}B SAAR.",pp(["sl_current_receipts","sl_current_exp","sl_net_saving","sl_net_borrowing"],[q,q0])+dp("sl_grant_share_current_receipts",q),"NIPA combined state/local national accounting, annualized","Not state budget gaps or legal balanced-budget status. Transfers overlap federal spending.","Matched share and USD billion conversion")
    o="2024-10-01"
    claim("foreign_aid",f"FY2025 assistance disbursements ${v('aid_disbursement_nominal',o)/1e9:.1f}B versus ${v('aid_disbursement_nominal','2023-10-01')/1e9:.1f}B FY2024; FY25 equals {dv('fy25_aid_disbursements_outlays',o):.2f}% of federal net outlays. Official dashboard reports about ${v('aid_official_obligations_fy25',o):.0f}B obligations.",pp(["aid_disbursement_nominal"],["2023-10-01",o])+pp(["aid_official_obligations_fy25"],[o])+dp("fy25_aid_disbursements_outlays",o),"ForeignAssistance.gov via dated Pew extract, official dashboard; federal MTS","Commitments and cash disbursements differ; not all spending abroad; reporting lag.","FY25 nominal disbursement scale comparison")
    claim("baseline","February 2026 CBO conditional baseline projects debt held by the public 100.6% of GDP in FY2026, 102.1% in FY2027, 107.7% FY2030 and 120.2% FY2036; FY2036 deficit 6.7% and net interest 4.6% of GDP.",pp(["cbo_baseline_debt_gdp"],["2025-10-01","2026-10-01","2029-10-01","2035-10-01"])+pp(["cbo_baseline_deficit_gdp","cbo_baseline_net_interest_gdp"],["2035-10-01"]),"February 2026 current-law baseline","Not actuals or new forecast at Dec cutoff; economics and law can change.",status="scenario")
    for name,records in [("series.csv",definitions.values()),("sources.csv",sources.values()),("observations.csv",observations.values()),("claims.csv",claims),("transforms.csv",transforms)]:
        write(bundle/name,vintage.SCHEMAS[name],records)
    (bundle/"preflight.json").write_text(json.dumps(dict(schema_version=1,release_id=RELEASE,chapter=TASK,mode="real",approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/13",series=list(resolved.values())),indent=2)+"\n")
    draw_charts(out,v,dx,fiscal,ytd,quarters)
    vintage.validate_bundle(bundle);snap=vintage.freeze(bundle,out/"snapshots");vintage.verify(snap)
    print(f"{len(definitions)} definitions; {len(observations)} observations; {len(sources)} sources; {len(claims)} claims; {len(derived)} derived table rows")
    for c in claims:print(c["claim_text"])

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
