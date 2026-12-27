"""Rebuild CH-10 from frozen publisher facts; no live network or future data."""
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
RELEASE, TASK = "v2026.12", "CH-10"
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
        with tempfile.TemporaryDirectory(prefix="ueo-ch10-parent-") as tmp:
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
              "flow_rate":"Matched period average rates; never sum", "index":"Matched index levels; never sum"}[m["period_type"]]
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
            srcid=f"ch10_{sid}_{geo}_{status}_{release}_{key}";oid=f"{sid}.{geo}.{start}.{end}"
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
    # Matched monthly and quarterly snapshots, not annualization of stocks.
    from calendar import monthrange
    monthly=[f"{y}-{m:02d}-01" for y in range(2019,2027) for m in range(1,13) if f"{y}-{m:02d}-01"<="2026-11-01"]
    quarters=[f"{y}-{m:02d}-01" for y in range(2019,2027) for m in (1,4,7,10) if f"{y}-{m:02d}-01"<="2026-07-01"]
    def optional(s,p):
        return next((r for r in by[s,"US"] if r["period_start"]==p and r["value"]),None)
    def v(s,p):
        r=optional(s,p)
        return float(r["value"]) if r else None
    # Compact anchor table: identical month/quarter in each year, latest date separate.
    trajectory=[]
    for sid,d in sorted(definitions.items()):
        rs=sorted((r for r in by[sid,"US"] if r["value"] and r["period_start"]>="2019-01-01"),key=lambda r:r["period_start"])
        if not rs:continue
        last=rs[-1]
        anchors=[r for r in rs if (r["period_start"][5:7]==last["period_start"][5:7] and (d["frequency"] in ("monthly","quarterly") or d["frequency"]=="daily" and sid.startswith("h41_")))]
        if d["frequency"]=="weekly":anchors=[last]
        if last not in anchors:anchors.append(last)
        for r in anchors:
            prev=next((a for a in anchors if int(a["period_start"][:4])==int(r["period_start"][:4])-1),None)
            trajectory.append(dict(series_id=sid,period_start=r["period_start"],period_end=r["period_end"],value=r["value"],unit=d["unit"],seasonal_adjustment=d["seasonal_adjustment"],status=r["status"],prior_year_value=prev["value"] if prev else "",change=fmt(float(r["value"])-float(prev["value"])) if prev else "",observation_id=r["observation_id"],prior_observation_id=prev["observation_id"] if prev else ""))
    write(out/"rolling_trajectory.csv",list(trajectory[0]),trajectory)
    # Calculate comparable ratios only on matched periods, preserve atomic provenance.
    derived=[]
    def calc(code,p,rs,operation,unit,method):
        if any(r is None for r in rs):return
        z=operation(*[float(r["value"]) for r in rs])
        derived.append(dict(indicator=code,period_start=p,period_end=rs[0]["period_end"],value=fmt(z),unit=unit,method=method,observation_ids=";".join(ids(*rs))))
    for p in monthly:
        calc("yield_10y_minus_2y",p,[optional("GS10",p),optional("GS2",p)],lambda a,b:a-b,"percentage points","10Y nominal treasury yield minus 2Y")
        prior=str(int(p[:4])-1)+p[4:]
        calc("policy_rate_less_trailing_cpi",p,[optional("FEDFUNDS",p),optional("CPIAUCSL",p),optional("CPIAUCSL",prior)],lambda a,b,c:a-100*(b/c-1),"percentage points","monthly effective funds rate minus trailing 12-month CPI-U SA change; ex post proxy")
        calc("all_loan_deposit_ratio",p,[optional("LOANS",p),optional("DPSACBM027SBOG",p)],lambda a,b:100*a/b,"percent","H.8 SA monthly loans / deposits")
        calc("all_cre_loan_ratio",p,[optional("CREACBM027SBOG",p),optional("LOANS",p)],lambda a,b:100*a/b,"percent","H.8 SA monthly CRE / loans")
        for g in ("large","small"):
            for suffix,num,den in [("cre_loan_ratio","cre","loans"),("loan_deposit_ratio","loans","deposits"),("cre_assets_ratio","cre","assets"),("cash_assets_ratio","cash","assets"),("ndfi_loan_ratio","ndfi","loans")]:
                calc(g+"_"+suffix,p,[optional(f"h8_{g}_{num}",p),optional(f"h8_{g}_{den}",p)],lambda a,b:100*a/b,"percent",f"H.8 {g} SA same-month {num} / {den}")
    write(out/"derived_indicators.csv",list(derived[0]),derived)
    dx={(r["indicator"],r["period_start"]):r for r in derived}
    def dv(s,p):return float(dx[s,p]["value"])
    def dp(s,p):return dx[s,p]["observation_ids"].split(";")
    # Exact parent lineage for claims; no inferred causality.
    claims=[];transforms=[]
    def claim(cid,txt,parents,scope,uncertainty,method=None):
        parents=list(dict.fromkeys(parents));src=sorted({observations[i]["source_id"] for i in parents});tid=""
        if method:
            tid="ch10_"+cid
            transforms.append(dict(transform_id=tid,method=method,version="1",code_ref="research/v2026.12/CH-10/build.py",parent_observation_ids=";".join(parents),parameters_json="{}",notes="Matched periods and denominators; source vintages retained."))
        claims.append(dict(claim_id="CH10_"+cid,release_id=RELEASE,task_id=TASK,claim_text=txt,evidence_type="derived" if method else "observed",observation_ids=";".join(parents),source_ids=";".join(src),transform_id=tid,scope=scope,uncertainty=uncertainty,review_status="pending",review_note="Author source/computation review; maintainer review pending."))
    n="2026-11-01";a="2025-11-01";q="2026-07-01";q0="2025-07-01";q2="2026-04-01"
    def pp(ss,ps):return ids(*(get(s,p) for s in ss for p in ps))
    claim("rate_regime",f"At November 2026 the monthly effective federal funds rate was {v('FEDFUNDS',n):.2f}%, 2-year Treasury yield {v('GS2',n):.2f}%, and 10-year yield {v('GS10',n):.2f}%. The December 9 decision set the target range to 4.00–4.25% effective December 10.",pp(["FEDFUNDS","GS2","GS10"],[n])+pp(["fomc_target_lower","fomc_target_upper"],["2026-12-09"]),"US nominal rates; monthly H.15 vs decision date","Target is not observed daily or monthly effective rate.")
    claim("curve_real",f"The 10Y–2Y spread in November 2026 was {dv('yield_10y_minus_2y',n):+.2f} pp; 10Y TIPS yield {v('FII10',n):.2f}%. Effective funds less trailing 12-month SA CPI inflation was {dv('policy_rate_less_trailing_cpi',n):+.2f} pp (not forward real policy rate).",dp("yield_10y_minus_2y",n)+dp("policy_rate_less_trailing_cpi",n)+pp(["FII10"],[n]),"US H.15 monthly and accepted CPI-U SA","Ex-post proxy, not expectation; TIPS yield includes liquidity and term premia.","Yield differences and matched trailing CPI inflation")
    p1="2025-12-17";p2="2026-12-16"
    claim("liquidity",f"Fed consolidated assets rose from ${v('h41_total_assets',p1)/1e6:.3f}T to ${v('h41_total_assets',p2)/1e6:.3f}T at matched mid-December Wednesdays. Reserve balances were ${v('h41_reserves',p2)/1e6:.3f}T and total reverse repos ${v('h41_reverse_repo',p2)/1e6:.3f}T.",pp(["h41_total_assets","h41_reserves","h41_reverse_repo"],[p1,p2]),"Federal Reserve H.4.1 selected Wednesday snapshots","Not ON RRP facility alone, nor financing capacity; not month-end.","USD million to trillion")
    claim("credit_growth",f"November 2026 H.8 loans and leases rose {pct(v('LOANS',n),v('LOANS',a)):+.1f}% YoY to ${v('LOANS',n)/1000:.2f}T; deposits rose {pct(v('DPSACBM027SBOG',n),v('DPSACBM027SBOG',a)):+.1f}% to ${v('DPSACBM027SBOG',n)/1000:.2f}T. C&I lending grew {pct(v('BUSLOANS',n),v('BUSLOANS',a)):+.1f}% and loans to NDFIs {pct(v('h8_all_ndfi',n),v('h8_all_ndfi',a)):+.1f}%.",pp(["LOANS","DPSACBM027SBOG","BUSLOANS","h8_all_ndfi"],[a,n]),"All US commercial banks H.8 SA monthly averages","Stocks, not originations; nominal levels; no allocation to specific investment purpose.","Matched YoY percentages and USD billion to trillion")
    claim("concentration",f"In November 2026, CRE was {dv('large_cre_loan_ratio',n):.1f}% of large domestic bank loans compared with {dv('small_cre_loan_ratio',n):.1f}% at other domestic banks. CRE/assets was {dv('large_cre_assets_ratio',n):.1f}% vs {dv('small_cre_assets_ratio',n):.1f}%; loans/deposits {dv('large_loan_deposit_ratio',n):.1f}% vs {dv('small_loan_deposit_ratio',n):.1f}%.",sum((dp(g+"_"+k,n) for g in ("large","small") for k in ("cre_loan_ratio","cre_assets_ratio","loan_deposit_ratio")),[]),"H.8 top 25 vs all other domestic banks; same period SA","Not legal regional bank classification; concentration not probability of default or capital adequacy.","Same-universe ratios")
    claim("fdic_profit",f"FDIC industry Q3 2026 net income ${v('fdic_net_income',q):.1f}B vs ${v('fdic_net_income',q0):.1f}B a year earlier and ${v('fdic_net_income',q2):.1f}B in Q2. ROA {v('fdic_roa',q):.2f}%, industry NIM {v('fdic_nim_industry',q):.2f}%; NIM {v('fdic_nim_gt250b',q):.2f}% at >$250B banks and {v('fdic_nim_1to10b',q):.2f}% at $1–10B institutions.",pp(["fdic_net_income","fdic_roa","fdic_nim_industry","fdic_nim_gt250b","fdic_nim_1to10b"],[q,q0,q2]),"FDIC insured institutions, quarterly flow and annualized ratios","Not same universe as H.8; ROA and NIM not capital-adjusted returns.")
    claim("fdic_losses",f"Unrealized investment securities losses were ${v('fdic_unrealized_losses',q):.1f}B in Q3 2026 vs ${v('fdic_unrealized_losses',q2):.1f}B in Q2; the original Q3 2025 print was ${v('fdic_unrealized_losses',q0):.1f}B. Realized gains/losses contributed −${abs(v('fdic_realized_securities_swing',q)):.2f}B to the Q3-vs-Q2 income change.",pp(["fdic_unrealized_losses"],[q,q2,q0])+pp(["fdic_realized_securities_swing"],[q]),"FDIC insured Call Report filers, original/current prints","Unrealized stock is not income statement flow; the realized figure is change, not total realized loss. No sum.")
    claim("asset_quality",f"FDIC Q3 2026 past-due/nonaccrual rate {v('fdic_pdna',q):.2f}% vs {v('fdic_pdna',q0):.2f}% a year prior; net charge-off rate {v('fdic_nco',q):.2f}% vs {v('fdic_nco',q0):.2f}%. Reserve coverage {v('fdic_reserve_coverage',q):.1f}% vs {v('fdic_reserve_coverage',q0):.1f}%.",pp(["fdic_pdna","fdic_nco","fdic_reserve_coverage"],[q,q0]),"FDIC industry ratios","PDNA 30+ days; reserve coverage denominator 90+ days/nonaccrual; annualized charge-off rate distinct.")
    claim("cre_quality",f"Q3 non-owner-occupied nonfarm nonresidential CRE PDNA was {v('fdic_cre_pdna_gt250b',q):.2f}% at >$250B banks, {v('fdic_cre_pdna_100to250b',q):.2f}% at $100–250B and {v('fdic_cre_pdna_1to10b',q):.2f}% at $1–10B. H.8 small-bank CRE concentrations and FDIC asset-size delinquency are different populations.",pp(["fdic_cre_pdna_gt250b","fdic_cre_pdna_100to250b","fdic_cre_pdna_1to10b"],[q])+dp("small_cre_loan_ratio",n)+dp("large_cre_loan_ratio",n),"FDIC Q3 CRE subset by size; H.8 November concentration","Different CRE definitions, denominators, cohorts and dates; do not multiply across scopes.")
    claim("capital_funding",f"Fed FSR Q2 2026 CET1 ratios: GSIBs {v('fsr_cet1_gsib',q2):.2f}%, large non-GSIBs {v('fsr_cet1_large_non_gsib',q2):.2f}%, other BHCs {v('fsr_cet1_other',q2):.2f}%. Uninsured deposits / assets {v('fsr_uninsured_assets',q2):.2f}% and short-term wholesale funding / assets {v('fsr_wholesale_assets',q2):.2f}%.",pp(["fsr_cet1_gsib","fsr_cet1_large_non_gsib","fsr_cet1_other","fsr_uninsured_assets","fsr_wholesale_assets"],[q2]),"Fed Financial Stability Report Nov 2026, Q2 regulatory data","CET1 risk-weighted; funding measures overlap and not same denominator as deposit share; not FDIC same universe.")
    claim("lending_standards",f"October 2026 SLOOS (Q3 conditions) net tightening C&I: large/middle firms {v('DRTSCILM',q):+.1f}%, small firms {v('DRTSCIS',q):+.1f}%; net stronger demand {v('DRSDCILM',q):+.1f}% and {v('DRSDCIS',q):+.1f}%. Nonfarm nonresidential CRE tightening {v('SUBLPDRCSN',q):+.1f}%, demand {v('SUBLPDRCDN',q):+.1f}%.",pp(["DRTSCILM","DRTSCIS","DRSDCILM","DRSDCIS","SUBLPDRCSN","SUBLPDRCDN"],[q]),"SLOOS domestic respondents (61); Q3 conditions","Net balance of respondents, not volume or rejection rate; firms sized by sales, not bank size.")
    oct26="2026-10-01";aug="2026-08-01"
    claim("consumer_credit",f"October G.19 nonmortgage credit outstanding ${v('TOTALSL',oct26)/1e6:.3f}T, revolving ${v('REVOLSL',oct26)/1e6:.3f}T; annualized monthly growth {v('g19_total_growth',oct26):+.1f}% total and {v('g19_revolving_growth',oct26):+.1f}% revolving. August commercial bank card accounts assessed interest {v('TERMCBCCINTNS',aug):.2f}% vs new 48-month auto loans {v('TERMCBAUTO48NS',aug):.2f}%.",pp(["TOTALSL","REVOLSL","g19_total_growth","g19_revolving_growth"],[oct26])+pp(["TERMCBCCINTNS","TERMCBAUTO48NS"],[aug]),"G.19 all lenders outstanding, commercial bank terms; latest periods differ","Preliminary October; terms last August; stock is not balance for each household.","USD million to trillion")
    claim("consumer_stress",f"Accepted CH-04 Q3 household debt service / DPI {v('TDSP',q):.2f}%, consumer debt service / DPI {v('CDSP',q):.2f}%; bank credit-card delinquency {v('DRCCLACBS',q):.2f}%. NY Fed panel flow into serious delinquency: credit cards {v('ny_card_serious_flow',q):.2f}%, auto {v('ny_auto_serious_flow',q):.2f}%.",pp(["TDSP","CDSP","DRCCLACBS","ny_card_serious_flow","ny_auto_serious_flow"],[q]),"Exact accepted CH-04 definitions and observations","Debt service household aggregate; H.8 delinquency 30+ stock vs NY Fed 90+ transition; distinct scopes.")
    claim("housing_finance",f"Accepted CH-05 Freddie Mac PMMS 30-year fixed mortgage rate was {v('pmms_30yr','2026-12-18'):.2f}% for the week ending Dec 24, 2026; the broad commercial-bank CRE delinquency rate in Q3 was {v('DRCRELEXFACBS',q):.2f}%. Accepted CH-04 NY Fed Q3 total household debt was ${v('ny_total_balance',q):.3f}T.",
          ids(get("pmms_30yr","2026-12-18"),get("DRCRELEXFACBS",q),get("ny_total_balance",q)),
          "Exact accepted CH-04/05 observations, different units and periods","PMMS survey quote not effective existing mortgage rate; CRE bank delinquency not household; NY Fed household debt universe broader than G.19.")
    # Published observation sets and claim transforms are mandatory replay outputs.
    for name,records in [("series.csv",definitions.values()),("sources.csv",sources.values()),("observations.csv",observations.values()),("claims.csv",claims),("transforms.csv",transforms)]:
        write(bundle/name,vintage.SCHEMAS[name],records)
    (bundle/"preflight.json").write_text(json.dumps(dict(schema_version=1,release_id=RELEASE,chapter=TASK,mode="real",approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/16",series=list(resolved.values())),indent=2)+"\n")
    draw_charts(out,by,v,dx,monthly,quarters)
    vintage.validate_bundle(bundle);snap=vintage.freeze(bundle,out/"snapshots");vintage.verify(snap)
    print(f"{len(definitions)} definitions; {len(observations)} observations; {len(sources)} sources; {len(claims)} claims; {len(derived)} derived table rows")
    for c in claims:print(c["claim_text"])

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
