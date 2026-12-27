"""Rebuild CH-09 from frozen publisher facts; no live network or future data."""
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
RELEASE, TASK = "v2026.12", "CH-09"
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
        with tempfile.TemporaryDirectory(prefix="ueo-ch09-parent-") as tmp:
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
              "stock":"End-period stock; never sum across dates",
              "flow_rate":"Matched period average rates; never sum", "index":"Matched index levels; never sum"}[m["period_type"]]
        note=m["note"]
        if m["release_date"] == "2026-04-30":
            note+=" Month-end conservative publication bound; month known, day not asserted."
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
            srcid=f"ch09_{sid}_{geo}_{status}_{release}_{key}";oid=f"{sid}.{geo}.{start}.{end}"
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
    # Complete Jan-Oct and rolling 12-month windows with exact atomic parent IDs.
    # Prefer official YTD aggregates where available (rounding differences vs component sums).
    def aggregate(sid,geo,start,end):
        rs=sorted([r for r in by[sid,geo] if start<=r["period_start"] and r["period_end"]<=end],key=lambda r:r["period_start"])
        from datetime import timedelta
        cursor=date.fromisoformat(start)
        for r in rs:
            if r["status"] not in ("observed","preliminary") or date.fromisoformat(r["period_start"])!=cursor:
                raise ValueError(f"incomplete {sid} {geo} {start} {end}")
            cursor=date.fromisoformat(r["period_end"])+timedelta(days=1)
        if cursor!=date.fromisoformat(end)+timedelta(days=1):
            raise ValueError(f"incomplete {sid} {geo} {start} {end}")
        return sum(float(r["value"]) for r in rs),rs

    rolling=[]
    look={}
    for (sid,geo),rs in sorted(by.items()):
        d=definitions[sid]
        if d["frequency"]!="monthly" or d["period_type"]!="flow" or not (sid.endswith("_monthly") and (sid.startswith(("bop_","import_","export_","real_","partner_")))):
            continue
        for y in range(2019,2027):
            for window,start in (("Jan-Oct",f"{y}-01-01"),("R12-Oct",f"{y-1}-11-01")):
                end=f"{y}-10-31"
                if start<d["start_date"] or end>d["end_date"]:continue
                official=ix.get((sid.removesuffix("_monthly")+"_ytd",geo,start,end)) if window=="Jan-Oct" else None
                if official:
                    v,parents=float(official["value"]),[official]
                else:
                    v,parents=aggregate(sid,geo,start,end)
                row=dict(series_id=sid,geography_id=geo,window=window,period_start=start,period_end=end,
                         value=fmt(v),unit=d["unit"],seasonal_adjustment=d["seasonal_adjustment"],
                         status="preliminary" if any(r["status"]=="preliminary" for r in parents) else "observed",
                         method="published aggregate" if official else "sum of complete displayed months",
                         observation_ids=";".join(ids(*parents)))
                look[sid,geo,window,y]=row
                rolling.append(row)
    for row in rolling:
        y=int(row["period_end"][:4])
        prev=look.get((row["series_id"],row["geography_id"],row["window"],y-1))
        row["prior_value"]=prev["value"] if prev else ""
        row["change"]=fmt(float(row["value"])-float(prev["value"])) if prev else ""
        row["percent_change"]=fmt(pct(float(row["value"]),float(prev["value"]))) if prev and float(prev["value"])>0 and float(row["value"])>=0 else ""
        row["prior_observation_ids"]=prev["observation_ids"] if prev else ""
    write(out/"rolling_trajectory.csv",list(rolling[0]),rolling)
    def w(s,y,geo="US",kind="Jan-Oct"):
        return look[s+"_monthly",geo,kind,y]
    def win(s,y,geo="US",kind="Jan-Oct"):
        return float(w(s,y,geo,kind)["value"])
    def wp(*ss,geo="US",ys=(2025,2026),kind="Jan-Oct"):
        return [o for s in ss for y in ys for o in w(s,y,geo,kind)["observation_ids"].split(";")]
    def yoy(s,geo="US"):return pct(win(s,2026,geo),win(s,2025,geo))
    names=["all","food","industrial","capital","auto","consumer","other"]
    composition=[]
    for direction in ("import","export"):
        for k in names:
            ns=direction+"_"+k;rs="real_"+ns
            for y in (2025,2026):
                n,r=win(ns,y),win(rs,y)
                composition.append(dict(direction=direction,end_use=k,year=y,period_start=f"{y}-01-01",period_end=f"{y}-10-31",
                    nominal_usd_million=fmt(n),real_chained_2017_usd_million=fmt(r),nominal_share_pct=fmt(100*n/win(direction+"_all",y)),
                    nominal_change_pct=fmt(yoy(ns)) if y==2026 else "",real_change_pct=fmt(yoy(rs)) if y==2026 else "",
                    observation_ids=";".join(wp(ns,rs,direction+"_all",ys=(y,)))))
    write(out/"end_use_composition.csv",list(composition[0]),composition)
    partners=[]
    for geo in ("MX","CA","CN","TW","VN","IN"):
        s=f"partner_imports_{geo}";ex=f"partner_exports_{geo}";bal=f"partner_balance_{geo}"
        for y in range(2019,2027):
            a=win(s,y,geo);b=win(ex,y,geo);c=win(bal,y,geo)
            world=ix.get(("customs_world_imports_ytd","US",f"{y}-01-01",f"{y}-10-31"))
            pp=wp(s,ex,bal,geo=geo,ys=(y,))+(ids(world) if world else [])
            partners.append(dict(partner=geo,period_start=f"{y}-01-01",period_end=f"{y}-10-31",imports_usd_million=fmt(a),
                exports_usd_million=fmt(b),balance_usd_million=fmt(c),world_import_share_pct=fmt(100*a/float(world["value"])) if world else "",
                change_pct=fmt(pct(a,win(s,y-1,geo))) if y>2019 else "",observation_ids=";".join(pp)))
    write(out/"partner_trajectory.csv",list(partners[0]),partners)
    minerals=[]
    for (s,g),rs in sorted(by.items()):
        if s.startswith("mineral_"):
            for r in rs:
                minerals.append(dict(series_id=s,geography_id=g,period_start=r["period_start"],period_end=r["period_end"],
                    unit=r["unit"],value=r["value"],status=r["status"],notes=r["notes"],observation_id=r["observation_id"]))
    write(out/"mineral_indicators.csv",list(minerals[0]),minerals)
    # Source rate denominator check uses the displayed numerator/denominator only, both rounded.
    duty=val("etrx_calculated_duty","2026-10-01")
    den=val("etrx_customs_value","2026-10-01")
    implied=100*duty/den
    cash=[]
    for fy in (2025,2026,2027):
        start=f"{fy-1}-10-01";end=f"{fy-1}-11-30"
        v,rs=aggregate("customs_cash_monthly","US",start,end)
        cash.append(dict(fiscal_year=fy,period_start=start,period_end=end,net_receipts_usd_million=fmt(v),observation_ids=";".join(ids(*rs))))
    write(out/"customs_cash_windows.csv",list(cash[0]),cash)
    claims=[];transforms=[]
    def claim(cid,txt,parents,scope,uncertainty,method=None,evidence="observed"):
        parents=list(dict.fromkeys(parents));src=sorted({observations[i]["source_id"] for i in parents});tid=""
        if method:
            tid="ch09_"+cid
            transforms.append(dict(transform_id=tid,method=method,version="1",code_ref="research/v2026.12/CH-09/build.py",
                parent_observation_ids=";".join(parents),parameters_json="{}",notes="Matched periods, exact sources and separate scopes."))
        claims.append(dict(claim_id="CH09_"+cid,release_id=RELEASE,task_id=TASK,claim_text=txt,
            evidence_type="derived" if method else evidence,observation_ids=";".join(parents),source_ids=";".join(src),
            transform_id=tid,scope=scope,uncertainty=uncertainty,review_status="pending",review_note="Author source/computation review; maintainer review pending."))
    b=lambda s,y:win(s,y)/1000
    claim("trade_balance",f"Jan–Oct 2026 total BOP trade deficit was ${abs(b('bop_balance_total',2026)):,.1f}B vs ${abs(b('bop_balance_total',2025)):,.1f}B in 2025. Goods deficit widened from ${abs(b('bop_balance_goods',2025)):,.1f}B to ${abs(b('bop_balance_goods',2026)):,.1f}B; services surplus increased from ${b('bop_balance_services',2025):,.1f}B to ${b('bop_balance_services',2026):,.1f}B.",
          wp("bop_balance_total","bop_balance_goods","bop_balance_services"),"US BOP goods and services, matched YTD nominal SA","Net balance hides component divergence; not fiscal deficit or current account.","USD million to billion; matched published windows")
    claim("monthly_swing",f"October nominal goods/services deficit was ${abs(val('bop_balance_total_monthly','2026-10-01'))/1000:.1f}B versus ${abs(val('bop_balance_total_monthly','2025-10-01'))/1000:.1f}B a year earlier; Jan–Oct exports {yoy('bop_exports_total'):+.1f}%, imports {yoy('bop_imports_total'):+.1f}%.",
          ids(get("bop_balance_total_monthly","2026-10-01"),get("bop_balance_total_monthly","2025-10-01"))+wp("bop_exports_total","bop_imports_total"),"US nominal BOP trade SA","Single month volatile, possible timing and price/mix shifts.","Matched month and year-to-date percent changes")
    claim("real_nominal",f"Jan–Oct Census goods imports rose {yoy('import_all'):+.1f}% nominal and {yoy('real_import_all'):+.1f}% in chained 2017 dollars. Goods exports rose {yoy('export_all'):+.1f}% nominal and {yoy('real_export_all'):+.1f}% real.",
          wp("import_all","real_import_all","export_all","real_export_all"),"US Census goods SA, Jan–Oct","Real chained dollars are not physical tonnage; non-additive categories; nominal-minus-real not a tariff measure.","Matched published YTD percentage changes")
    claim("mix",f"Jan–Oct capital-goods imports rose {yoy('import_capital'):+.1f}% nominal / {yoy('real_import_capital'):+.1f}% real, while consumer goods fell {yoy('import_consumer'):+.1f}% / {yoy('real_import_consumer'):+.1f}% and industrial supplies {yoy('import_industrial'):+.1f}% / {yoy('real_import_industrial'):+.1f}%. Capital share of nominal goods imports rose from {100*win('import_capital',2025)/win('import_all',2025):.1f}% to {100*win('import_capital',2026)/win('import_all',2026):.1f}%.",
          wp("import_all","import_capital","real_import_capital","import_consumer","real_import_consumer","import_industrial","real_import_industrial"),
          "Census basis US goods Jan–Oct","End-use is classification, not domestic final demand; capital equipment not all AI or final investment.","Matched percent change; nominal category/nominal total")
    comp=["computers","computer_accessories","semiconductors","telecom_equipment"]
    c0,c1=[sum(val("commodity_"+s,f"{y}-01-01") for s in comp) for y in (2025,2026)]
    claim("hardware",f"Four selected Census end-use categories (computers, accessories, semiconductors, telecom equipment) rose from ${c0/1000:.1f}B to ${c1/1000:.1f}B in Jan–Oct; their ${(c1-c0)/1000:.1f}B increase compares with total capital goods growth of ${(win('import_capital',2026)-win('import_capital',2025))/1000:.1f}B.",
          ids(*(get("commodity_"+s,f"{y}-01-01") for s in comp for y in (2025,2026)))+wp("import_capital"),
          "Census Exhibit 8 SA nominal matched YTD","These are disjoint end-use categories, not AI-only; do not equate with domestic hyperscaler spend or delivered productive capital.","Sum selected categories; USD million to billion")
    pp={ (r["partner"],int(r["period_end"][:4])):r for r in partners}
    def share(g,y):return float(pp[g,y]["world_import_share_pct"])
    claim("origins",f"Selected Jan–Oct US goods import shares: China {share('CN',2025):.1f}% to {share('CN',2026):.1f}%; Taiwan {share('TW',2025):.1f}% to {share('TW',2026):.1f}%; Vietnam {share('VN',2025):.1f}% to {share('VN',2026):.1f}%; Mexico {share('MX',2025):.1f}% to {share('MX',2026):.1f}%.",
          [o for g in ("CN","TW","VN","MX") for y in (2025,2026) for o in pp[g,y]["observation_ids"].split(";")],
         "Census general goods imports NSA","Selected counterparties; origin is not upstream input origin, ultimate ownership or proof of transshipment. World total not SA denominator.","Sum Jan–Oct bilateral monthly imports / published NSA worldwide customs imports")
    claim("petroleum",f"Jan–Oct nominal petroleum product surplus rose from ${val('petroleum_balance_ytd','2025-01-01')/1000:.1f}B to ${val('petroleum_balance_ytd','2026-01-01')/1000:.1f}B. Petroleum exports ${val('petroleum_exports_ytd','2026-01-01')/1000:.1f}B, imports ${val('petroleum_imports_ytd','2026-01-01')/1000:.1f}B.",
          ids(*(get("petroleum_"+s+"_ytd",f"{y}-01-01") for s in ("balance","exports","imports") for y in (2025,2026))),"Census end-use petroleum products nominal SA Jan–Oct","Different scope and window from CH-08 EIA gross crude volumes and LNG; cannot infer physical quantity from dollar values.","USD million to billion")
    claim("customs_rate",f"October 2026 ETRX first print (ex-HS98/99) reports ${duty:.2f}B calculated duty on ${den:.2f}B consumption-import customs value, implying {implied:.2f}% (published 6.56%). October 2025 first print was 11.39%; PWBM independently displays 6.5% October 2026.",
          ids(*(get(s,"2026-10-01") for s in ("etrx_calculated_duty","etrx_customs_value","etrx_duty_rate","pwbm_rate")),get("etrx_duty_rate","2025-10-01")),
          "Secondary Census/USITC-based series, consumption imports, nominal NSA","Not official direct DataWeb extraction, duties estimated at customs entry, not cash or tariff incidence; PWBM scope differs. ETRX CC BY 4.0.","100 × displayed calculated duty / matched customs value")
    claim("composition_rate",f"PWBM reports October 2026 effective rates 41.0% steel/aluminum, 13.8% autos, 0.2% computers/semiconductors, 21.7% China; AI-related hardware import share rose from 8.0% (Oct 2024) to 16.9% (Oct 2025) to 29.5% (Oct 2026), with 9.2% rate on all other imports.",
          ids(*(get(s,"2026-10-01") for s in ("pwbm_steel_rate","pwbm_auto_rate","pwbm_computer_rate","pwbm_china_rate","pwbm_other_rate")),*(get("pwbm_ai_share",f"{y}-10-01") for y in (2024,2025,2026))),
          "PWBM methodology-specific product/partner rates and mix","Secondary, December update changed product group coding; categories not equivalent to Census end-use. Not causal estimate.")
    cash25=val("customs_cash_fy","2024-10-01");cash26=val("customs_cash_fy","2025-10-01")
    claim("customs_cash",f"Treasury net customs duty receipts FY2025 ${cash25/1000:.1f}B, FY2026 ${cash26/1000:.1f}B. Oct–Nov FY2027 ${float(cash[-1]['net_receipts_usd_million'])/1000:.1f}B vs ${float(cash[-2]['net_receipts_usd_million'])/1000:.1f}B FY2026. May–July 2026 net monthly receipts were negative.",
          ids(get("customs_cash_fy","2024-10-01"),get("customs_cash_fy","2025-10-01"),*(get("customs_cash_monthly",f"2026-{m:02d}-01") for m in (5,6,7)))+[o for r in cash[-2:] for o in r["observation_ids"].split(";")],
          "US Treasury cash fiscal year, net of refunds","Receipt timing, refunds and other adjustments differ from duties calculated at entry; no cash/import ratio.","Sum fiscal Oct–Nov monthly cash; USD million to billion")
    pids=ids(*(get(s,"2026-11-01") for s in ("import_all_yoy_release","import_fuel_yoy_release","import_nonfuel_yoy_release")))
    claim("import_prices",f"November 2026 BLS import price index YoY: all {val('import_all_yoy_release','2026-11-01'):+.1f}%, fuel {val('import_fuel_yoy_release','2026-11-01'):+.1f}%, nonfuel {val('import_nonfuel_yoy_release','2026-11-01'):+.1f}%.",
          pids,"Accepted CH-06 BLS release; November unadjusted YoY","Import price indexes exclude duties; not tariff-inclusive landed costs or CPI. No pass-through inference.")
    claim("materials",f"USGS estimated 2025 net import reliance: natural graphite 100%, gallium 100% (reported consumption), cobalt 79%, rare-earth compounds/metals 67%, copper 57%, nickel 41%; lithium >50% (bound, production/consumption withheld).",
          ids(*(get("mineral_"+s+"_reliance","2025-01-01") for s in ("graphite","gallium","cobalt","rare_earth","copper","nickel")),get("mineral_lithium_reliance_bound","2025-01-01")),
          "USGS 2025 estimates; separate commodity scopes","Reliance differs from gross import share, production concentration, supply substitutability and mineral content embedded in imported goods.")
    claim("material_origins","USGS 2021–24 import-source shares: China's share of rare-earth compounds/metals 71% and natural graphite 46%; Chile supplied 68% of refined copper and 54% of lithium, Argentina 43% of lithium; Canada supplied 44% of primary nickel.",
          ids(*(get("mineral_"+s+"_origin","2021-01-01",geo=g) for s,g in (("rare_earth","CN"),("graphite","CN"),("copper","CL"),("lithium","CL"),("lithium","AR"),("nickel","CA")))),
          "USGS four-year import shares","Direct source location, not ultimate mining and refining origin; rare earth China includes Hong Kong. No product-level HHI across entire supply chain.")
    claim("physical",f"USGS estimated refined copper imports {val('mineral_copper_imports','2025-01-01')/1000:.1f} million metric tons copper content in 2025 vs {val('mineral_copper_imports','2024-01-01')/1000:.3f} million in 2024; rare-earth concentrate output {val('mineral_rare_earth_mine','2025-01-01'):,.0f} metric tons REO equivalent and compounds/metals production {val('mineral_rare_earth_processed','2025-01-01'):,.0f} metric tons. Mining and processing are not interchangeable.",
          ids(*(get("mineral_copper_imports",f"{y}-01-01") for y in (2024,2025)),get("mineral_rare_earth_mine","2025-01-01"),get("mineral_rare_earth_processed","2025-01-01")),
          "USGS physical statistics, 2025 estimates","Commodity content bases differ, no aggregation across commodities; no 2026 mine-output claim.","Convert thousand metric tons to million")
    for name,records in [("series.csv",definitions.values()),("sources.csv",sources.values()),("observations.csv",observations.values()),("claims.csv",claims),("transforms.csv",transforms)]:
        write(bundle/name,vintage.SCHEMAS[name],records)
    (bundle/"preflight.json").write_text(json.dumps(dict(schema_version=1,release_id=RELEASE,chapter=TASK,mode="real",approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/15",series=list(resolved.values())),indent=2)+"\n")
    draw_charts(out,by,get,win,partners,cash)
    vintage.validate_bundle(bundle);snap=vintage.freeze(bundle,out/"snapshots");vintage.verify(snap)
    print(f"{len(definitions)} definitions; {len(observations)} observations; {len(sources)} sources; {len(claims)} claims")
    for c in claims:print(c["claim_text"])

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
