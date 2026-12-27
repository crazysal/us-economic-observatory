"""Rebuild CH-12 from frozen publisher facts; no live network or future data."""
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
RELEASE, TASK = "v2026.12", "CH-12"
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
        with tempfile.TemporaryDirectory(prefix="ueo-ch12-parent-") as tmp:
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
            srcid=f"ch12_{sid}_{geo}_{status}_{release}_{key}";oid=f"{sid}.{geo}.{start}.{end}"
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

    by=defaultdict(list)
    for r in observations.values():
        by[r["series_id"],r["geography_id"]].append(r)
    ix={(r["series_id"],r["geography_id"],r["period_start"]):r for r in observations.values()}
    def get(s,p,g="US"):
        return ix.get((s,g,p))
    def v(s,p,g="US"):
        r=get(s,p,g)
        return float(r["value"]) if r and r["value"] else None
    def ids(*rs):return [r["observation_id"] for r in rs if r]
    def keys(ss,ps,g="US"):return ids(*(get(s,p,g) for s in ss for p in ps))
    quarters=[f"{y}-{m:02d}-01" for y in range(2019,2027) for m in (1,4,7,10) if f"{y}-{m:02d}-01"<="2026-07-01"]
    months=[f"{y}-{m:02d}-01" for y in range(2019,2027) for m in range(1,13) if f"{y}-{m:02d}-01"<="2026-11-01"]
    trajectory=[]
    for (sid,geo),rs in sorted(by.items()):
        for r in sorted(rs,key=lambda x:x["period_start"]):
            if r["period_end"]<"2019-01-01":continue
            trajectory.append(dict(series_id=sid,geography_id=geo,period_start=r["period_start"],period_end=r["period_end"],value=r["value"],unit=r["unit"],seasonal_adjustment=r["seasonal_adjustment"],price_basis=r["price_basis"],status=r["status"],observation_id=r["observation_id"]))
    write(out/"rolling_trajectory.csv",list(trajectory[0]),trajectory)
    derived=[]
    def calc(code,p,end,rs,operation,unit,method,geo="US"):
        if any(r is None or r["value"]=="" or r["status"] not in vintage.MEASURED for r in rs):return
        z=operation(*[float(r["value"]) for r in rs])
        derived.append(dict(indicator=code,geography_id=geo,period_start=p,period_end=end,value=fmt(z),unit=unit,method=method,observation_ids=";".join(ids(*rs))))
    for j,q in enumerate(quarters):
        ca=get("IEABC",q);end=ca["period_end"];gdp=get("gdp_nominal",q)
        calc("current_account_gdp",q,end,[ca,gdp],lambda a,b:100*a/(1000*b/4),"percent","SA quarterly CA / same quarter nominal GDP SAAR divided by four")
        calc("niip_gdp",q,end,[get("IIPUSNETIQ",q),gdp],lambda a,b:100*a/(1000*b),"percent","End-quarter IIP / annualized same-quarter GDP; stock/annual output scaling")
        calc("equity_liabilities_gdp",q,end,[get("BOGZ1LM883164105Q",q),gdp],lambda a,b:100*a/(1000*b),"percent","Z.1 corporate equity liability market-value stock / annualized GDP; not listed-index market cap")
        if j>=3:
            qs=quarters[j-3:j+1]
            calc("ca_4q",qs[0],end,[get("IEABC",p) for p in qs],lambda *a:sum(a),"USD million","Sum four SA quarterly flows; window ends current quarter")
            calc("ca_4q_gdp",qs[0],end,[get("IEABC",p) for p in qs]+[get("gdp_nominal",p) for p in qs],lambda *a:100*sum(a[:4])/(1000*sum(a[4:])/4),"percent","Trailing four SA current-account quarters / sum four quarterly nominal output flows")
        if j:
            calc("niip_change",q,end,[get("IIPUSNETIQ",q),get("IIPUSNETIQ",quarters[j-1])],lambda a,b:a-b,"USD million","Quarter-end NIIP change, not flow")
    for p in months:
        r=get("GS10",p)
        if r:
            calc("treasury_10y_2y",p,r["period_end"],[r,get("GS2",p)],lambda a,b:a-b,"percentage points","Monthly mean constant-maturity yields, 10-year less 2-year")
            calc("treasury_10y_breakeven",p,r["period_end"],[r,get("FII10",p)],lambda a,b:a-b,"percentage points","10-year nominal less inflation-indexed Treasury monthly yield; approximate breakeven, not expected inflation alone")
    for y in range(2019,2027):
        p=f"{y-1}-10-01"
        calc("spy_nav_change",p,f"{y}-09-30",[get("spy_fy_nav_end",p),get("spy_fy_nav_start",p)],lambda a,b:pct(a,b),"percent","End NAV / start NAV minus one; excludes reinvested distributions; not secondary-market price return")
    calc("equal_weight_relative", "2026-01-01","2026-11-30",[get("rsp_ytd","2026-01-01"),get("spy_ytd","2026-01-01")],lambda a,b:a-b,"percentage points","Difference of fund NAV total returns, same Jan-Nov window")
    p="2026-09-30"
    calc("spy_selected_industry_share",p,p,[get("spy_"+s+"_weight",p) for s in ("semi","software","hardware","interactive")],lambda *a:sum(a),"percent of fund net assets","Sum selected non-overlapping industry groups in statutory report")
    for y in range(2019,2026):
        p=f"{y}-01-01"
        calc("fdi_greenfield_share",p,f"{y}-12-31",[get("fdi_new_est",p),get("fdi_new_exp",p),get("fdi_new_total",p)],lambda a,b,c:100*(a+b)/c,"percent","First-year establishment plus expansion / all new FDI expenditures")
    for p in [f"{y}-{m:02d}-01" for y,m in [(2025,10),(2025,11),(2025,12),*((2026,m) for m in range(1,11))]]:
        r=get("tic_holdings",p,"TOTAL")
        calc("tic_official_share",p,r["period_end"],[get("tic_official",p,"OFFICIAL"),r],lambda a,b:100*a/b,"percent","Foreign official / same-vintage total foreign holdings (TIC)",geo="TOTAL")
    write(out/"derived_indicators.csv",list(derived[0]),derived)
    dx={(r["indicator"],r["geography_id"],r["period_start"]):r for r in derived}
    def dv(s,p,g="US"):return float(dx[s,g,p]["value"])
    def dp(s,p,g="US"):return dx[s,g,p]["observation_ids"].split(";")
    claims=[];transforms=[]
    def claim(cid,txt,parents,scope,uncertainty,method=None,status=None):
        parents=list(dict.fromkeys(parents));src=sorted({observations[i]["source_id"] for i in parents});tid=""
        if method:
            tid="ch12_"+cid
            transforms.append(dict(transform_id=tid,method=method,version="1",code_ref="research/v2026.12/CH-12/build.py",parent_observation_ids=";".join(parents),parameters_json="{}",notes="Matched periods, units and source vintages."))
        claims.append(dict(claim_id="CH12_"+cid,release_id=RELEASE,task_id=TASK,claim_text=txt,evidence_type=status or ("derived" if method else "observed"),observation_ids=";".join(parents),source_ids=";".join(src),transform_id=tid,scope=scope,uncertainty=uncertainty,review_status="pending",review_note="Author source/computation review; maintainer review pending."))
    q="2026-07-01";q2="2026-04-01";q0="2019-10-01";m="2026-11-01";m0="2025-11-01"
    claim("equity",f"Domestic-sector corporate equity liabilities reached USD {v('BOGZ1LM883164105Q',q)/1e6:.2f}T in Q3 2026 vs {v('BOGZ1LM883164105Q',q0)/1e6:.2f}T at end-2019; {dv('equity_liabilities_gdp',q):.1f}% of annualized GDP.",keys(["BOGZ1LM883164105Q"],[q,q0])+dp("equity_liabilities_gdp",q),"Fed Financial Accounts, all domestic sectors","Includes market-value estimates beyond listed equities; stock changes include issuance and valuation; not index return or capital spending.","USD million to trillion, stock/annualized GDP")
    p="2026-01-01";fy="2025-10-01"
    claim("breadth",f"Through Nov 30 2026 SPY fund NAV total return {v('spy_ytd',p):.2f}% versus RSP {v('rsp_ytd',p):.2f}%, equal-weight proxy ahead by {dv('equal_weight_relative',p):.2f} pp. SPY FY ended Sep 30 returned {v('spy_fy_total_return',fy):.2f}% versus {dv('spy_nav_change',fy):.2f}% NAV appreciation without distributions.",dp("equal_weight_relative",p)+dp("spy_nav_change",fy)+keys(["spy_fy_total_return"],[fy]),"Issuer-reported fund facts; distinct YTD and fund fiscal-year windows","Fund returns net of expenses; relative weighting is a breadth proxy, not advance/decline count or index price return.","Matched YTD difference, FY NAV percentage change")
    claim("concentration",f"Four selected industry groups (semiconductors, software, technology hardware, interactive media) accounted for {dv('spy_selected_industry_share','2026-09-30'):.1f}% of SPY net assets at September 30.",dp("spy_selected_industry_share","2026-09-30"),"SEC annual report actual fund weights","Selected industries not identical to tech sector or top ten stocks; no licensed index holdings history.","Sum nonoverlapping disclosed industry weights")
    claim("rates",f"November 2026 10-year Treasury yield {v('GS10',m):.2f}%, 2-year {v('GS2',m):.2f}%, 10y–2y {dv('treasury_10y_2y',m):+.2f} pp; 10-year real yield {v('FII10',m):.2f}%. September 2026 Fed model excess bond premium {v('ebp','2026-09-01'):+.2f} pp.",dp("treasury_10y_2y",m)+keys(["FII10"],[m])+keys(["ebp"],["2026-09-01"]),"Accepted CH-10 H.15 monthly means and Fed November FSR model","EBP is not OAS; negative means above-average risk appetite in model; spreads and yields have different benchmarks.","Yield differences")
    claim("credit_spread","Fed November FSR described October 28 high-yield OAS at approximately 3 pp and triple-B OAS at approximately 1 pp; both were toward low end of their historical ranges.",keys(["bbb_oas_approx","hy_oas_approx"],["2026-10-28"]),"Fed FSR accessible narrative; source stated approximations","ICE exact index levels/history are restricted; rounded approximations are not a licensed historical series.")
    claim("dollar",f"Broad nominal dollar index {v('TWEXBGSMTH',m):.2f} in Nov 2026 vs {v('TWEXBGSMTH',m0):.2f} Nov 2025; real broad index {v('RTWEXBGS',m):.2f} vs {v('RTWEXBGS',m0):.2f} (Jan 2006=100).",keys(["TWEXBGSMTH","RTWEXBGS"],[m,m0]),"Federal Reserve trade-weighted indices","Real exchange rate is relative-price adjusted; not a direct export competitiveness or trade balance forecast.")
    claim("metals",f"World Bank November average gold USD {v('wb_gold_monthly',m,'WORLD'):,.0f}/troy oz, copper USD {v('wb_copper_monthly',m,'WORLD'):,.0f}/metric ton vs October {v('wb_gold_monthly','2026-10-01','WORLD'):,.0f} and {v('wb_copper_monthly','2026-10-01','WORLD'):,.0f}.",keys(["wb_gold_monthly","wb_copper_monthly"],["2026-10-01",m],"WORLD"),"World Bank December Pink Sheet nominal monthly averages","Not futures holdings or total return; commodity benchmarks can diverge from US realized import prices.")
    claim("current_account",f"Q3 2026 current-account deficit USD {-v('IEABC',q)/1000:.1f}B vs {-v('IEABC',q2)/1000:.1f}B in Q2; {abs(dv('current_account_gdp',q)):.2f}% of matched quarterly GDP. Goods deficit {-v('IEABCG',q)/1000:.1f}B, services surplus {v('IEABCS',q)/1000:.1f}B, primary and secondary balances {v('IEABCPI',q)/1000:.1f}B and {v('IEABCSI',q)/1000:.1f}B.",keys(["IEABC","IEABCG","IEABCS","IEABCPI","IEABCSI"],[q,q2])+dp("current_account_gdp",q),"BEA ITA SA quarterly flows + accepted CH-01 GDP","December 18 vintage and December 23 GDP denominator may differ slightly from BEA published ratio; component rounding; goods/services not identical to CH-09 monthly series.","Matched flow/GDP")
    claim("external_position",f"Q3 2026 assets USD {v('IIPUSASSQ',q)/1e6:.2f}T, liabilities {v('IIPUSLIAQ',q)/1e6:.2f}T, net position {v('IIPUSNETIQ',q)/1e6:.2f}T ({dv('niip_gdp',q):.1f}% of annualized GDP); changed {dv('niip_change',q)/1000:.1f}B from Q2 while net financial-account transactions were {v('IEANLF',q)/1000:.1f}B.",keys(["IIPUSASSQ","IIPUSLIAQ","IIPUSNETIQ","IEANLF"],[q])+dp("niip_gdp",q)+dp("niip_change",q),"BEA IIP end-quarter positions, ITA SA transactions; GDP denominator","Not all liabilities debt; IIP change includes financial transactions, market, currency and other valuation changes. SA transactions not an exact NSA position bridge.","Stock/annualized GDP and difference")
    p="2025-01-01"
    claim("direct_investment",f"End-2025 historical-cost outward FDI USD {v('fdi_out',p):.2f}T and inward {v('fdi_in',p):.2f}T. First-year new inward expenditure {v('fdi_new_total',p):.1f}B (revised 2024 {v('fdi_new_total','2024-01-01'):.1f}B); greenfield share {dv('fdi_greenfield_share',p):.1f}%, employees at affected businesses {v('fdi_new_employees',p):,.0f}.",keys(["fdi_out","fdi_in","fdi_new_employees","fdi_new_total"],[p])+keys(["fdi_new_total"],["2024-01-01"])+dp("fdi_greenfield_share",p),"BEA historical-cost directional FDI and BE-13 first-year expenditure","Expenditures dominated by acquisitions; not net inflows, capital-stock change, incremental jobs or market-value IIP.","Greenfield share")
    p="2026-10-01";old="2025-10-01"
    claim("treasury_holders",f"October 2026 foreign holdings USD {v('tic_holdings',p,'TOTAL')/1000:.3f}T vs {v('tic_holdings',old,'TOTAL')/1000:.3f}T Oct 2025; official share {dv('tic_official_share',p,'TOTAL'):.1f}% vs {dv('tic_official_share',old,'TOTAL'):.1f}%. Japan {v('tic_holdings',p,'JP'):.1f}B, UK {v('tic_holdings',p,'GB'):.1f}B, mainland China {v('tic_holdings',p,'CN'):.1f}B.",dp("tic_official_share",p,"TOTAL")+dp("tic_official_share",old,"TOTAL")+sum((keys(["tic_holdings"],[p,old],g) for g in ("JP","GB","CN")),[]),"Treasury TIC Table 5; October reporting windows","Custody residence not ultimate ownership or official reserve purchases; valuation and benchmark revisions affect holdings.","Share of foreign holdings only")
    p="2025-01-01"
    claim("global_history",f"IMF October 2026 WEO estimated 2025 real GDP growth US {v('weo_growth',p,'US'):.1f}%, euro area {v('weo_growth',p,'EA'):.1f}%, China {v('weo_growth',p,'CN'):.1f}%, Japan {v('weo_growth',p,'JP'):.1f}%; annual average inflation respectively {v('weo_inflation',p,'US'):.1f}%, {v('weo_inflation',p,'EA'):.1f}%, {v('weo_inflation',p,'CN'):.1f}%, {v('weo_inflation',p,'JP'):.1f}%.",sum((keys(["weo_growth","weo_inflation"],[p],g) for g in ("US","EA","CN","JP")),[]),"IMF WEO October 2026 historical estimates","Country price measures and revisions; not December/December CPI. India fiscal year separate.")
    claim("global_projection","IMF October WEO projected US real GDP growth 2.3% in 2026 and 2027; December OECD forecast 2.5% and 2.4% respectively. IMF projected China 4.5% and 4.0%; OECD 4.6% and 4.3%.",sum((keys(["weo_growth","oecd_growth"],["2026-01-01","2027-01-01"],g) for g in ("US","CN")),[]),"Two published conditional scenarios, not actuals","Forecast date and assumptions differ; not forecasts generated by observatory.",status="scenario")
    claim("productivity","OECD 2024 total-economy GDP/hour growth was 2.2% US, −0.3% Germany, −1.3% Japan, 1.8% Korea; US level USD 84.1 per hour at constant 2020 PPP.",sum((keys(["oecd_productivity_growth"],["2024-01-01"],g) for g in ("US","DE","JP","KR")),[])+keys(["oecd_productivity_level"],["2024-01-01"],"US"),"OECD 2026 Compendium, 2024 estimate","GDP/hour is not wage productivity or US nonfarm-business output/hour; cross-country PPP and MNE distortions.")
    claim("regional_fiscal","IMF Western Hemisphere October 2026 estimates for 2025 general government gross debt were 124.4% of GDP in the US, 113.6% Canada and 61.7% Mexico; primary balances were −3.9%, −1.9% and +1.2% respectively.",sum((keys(["reo_gov_debt","reo_primary_balance"],["2025-01-01"],g) for g in ("US","CA","MX")),[]),"IMF regional fiscal estimates, not CH-11 federal-only fiscal years","Country reporting and government coverage differ; gross debt differs from public-held federal debt. 2026–28 projections stored separately.")
    for name,records in [("series.csv",definitions.values()),("sources.csv",sources.values()),("observations.csv",observations.values()),("claims.csv",claims),("transforms.csv",transforms)]:
        write(bundle/name,vintage.SCHEMAS[name],records)
    (bundle/"preflight.json").write_text(json.dumps(dict(schema_version=1,release_id=RELEASE,chapter=TASK,mode="real",approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/14",series=list(resolved.values())),indent=2)+"\n")
    draw_charts(out,v,dx,quarters,months)
    vintage.validate_bundle(bundle);snap=vintage.freeze(bundle,out/"snapshots");vintage.verify(snap)
    print(f"{len(definitions)} definitions; {len(observations)} observations; {len(sources)} sources; {len(claims)} claims; {len(derived)} derived table rows")
    for c in claims:print(c["claim_text"])

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
