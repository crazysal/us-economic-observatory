"""Rebuild CH-08 from frozen publisher facts; no live network or future data."""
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
RELEASE, TASK = "v2026.12", "CH-08"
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
        with tempfile.TemporaryDirectory(prefix="ueo-ch08-parent-") as tmp:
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
              "flow_rate":"Matched period average rates; never sum"}[m["period_type"]]
        note=m["note"]
        if m["release_date"] in ("2026-06-30","2024-12-31"):
            note+=" Month-end conservative publication bound; month known, day not asserted."
        d=dict(series_id=sid,definition_version="1",concept=m["concept"],publisher=m["publisher"],
               series_code=m["selector"],frequency=m["frequency"],unit=m["unit"],scale=str(m["scale"]),
               seasonal_adjustment="NSA",price_basis=m["price_basis"],geography_scope=m["geography_scope"],
               period_type=m["period_type"],aggregation_rule=rule,
               revision_policy="Freeze displayed vintage; preserve and compare later revisions separately",
               start_date=min(r["period_start"] for r in rs),end_date=max(r["period_end"] for r in rs),
               comparable_to="",break_note=note)
        definitions[sid]=d
        resolved[sid]=dict(series_id=sid,definition_version="1",source_key=m["publisher"],selector=m["selector"],
                geographies=geos,redistribution_status=m["redistribution_status"],
                vintage_strategy="Dated publisher display; frozen numeric facts, no external raw PDF or page",
                coverage_note=note,definition_evidence_url=m["url"],vintage_evidence_url=m["url"],rights_evidence_url=m["rights_url"])
        release=m["release_date"]
        available=m["available_at_utc"] or datetime.combine(date.fromisoformat(release),time(23,59,59),
                    ZoneInfo("America/Los_Angeles" if m["publisher"]=="Lawrence Berkeley National Laboratory" else "America/New_York")).astimezone(timezone.utc).isoformat()
        for r in rs:
            geo,start,end,status=(r[k] for k in ("geography_id","period_start","period_end","status"))
            srcid=f"ch08_{sid}_{geo}_{status}";oid=f"{sid}.{geo}.{start}.{end}"
            s=dict(source_id=srcid,release_id=RELEASE,publisher=d["publisher"],title=d["concept"],
                series_code=d["series_code"],source_url=m["url"],data_access_url=m["url"],frequency=d["frequency"],
                unit=d["unit"],scale=d["scale"],geography=geo,seasonal_adjustment=d["seasonal_adjustment"],
                price_basis=d["price_basis"],data_vintage=release+" displayed",release_date=release,
                available_at_utc=available,availability_ref=m["url"],retrieved_at_utc=meta["retrieved_at"],
                source_status=status,redistribution_status=m["redistribution_status"],raw_ref=m["url"],sha256="",notes=note)
            if srcid in sources and sources[srcid]!=s:raise ValueError(f"source conflict {srcid}")
            if oid in observations:raise ValueError(f"duplicate observation {oid}")
            sources[srcid]=s
            observations[oid]=dict(observation_id=oid,release_id=RELEASE,series_id=sid,definition_version="1",
                geography_id=geo,period_start=start,period_end=end,period_type=d["period_type"],value=r["value"],
                unit=d["unit"],scale=d["scale"],seasonal_adjustment=d["seasonal_adjustment"],price_basis=d["price_basis"],
                status=status,release_date=release,vintage=s["data_vintage"],source_id=srcid,raw_ref=s["raw_ref"],
                transform_id="",notes="End-period stock" if d["period_type"]=="stock" else "")

    ix={(r["series_id"],r["geography_id"],r["period_start"],r["period_end"]):r for r in observations.values()}
    by=defaultdict(list)
    for r in observations.values():
        by[r["series_id"],r["geography_id"]].append(r)
    def get(s,start,end=None,geo="US"):
        if end is not None:return ix[s,geo,start,end]
        return next(r for r in by[s,geo] if r["period_start"]==start)
    def val(s,start,end=None,geo="US"):return float(get(s,start,end,geo)["value"])
    def ids(*rs):return [r["observation_id"] for r in rs]
    def window(s,y,kind="YTD"):
        return get(s+"_window",f"{y}-01-01" if kind=="YTD" else f"{y-1}-11-01",f"{y}-10-31")
    def win(s,y,kind="YTD"):return float(window(s,y,kind)["value"])
    def yoy(s,y=2026,kind="YTD"):return pct(win(s,y,kind),win(s,y-1,kind))
    # Annual and published-window comparisons plus matched latest calendar months.
    # Complete monthly point panels remain in the normalized bundle.
    trajectory=[]
    for (sid,g),rs in sorted(by.items()):
        lookup={(r["period_start"][4:],r["period_end"][4:],int(r["period_end"][:4])):r for r in rs
                if r["status"] in ("observed","preliminary") and r["value"]}
        latest_month=max(r["period_end"] for r in rs)[5:7]
        for r in sorted(rs,key=lambda r:(r["period_end"],r["period_start"])):
            if definitions[sid]["frequency"]=="monthly" and r["period_end"][5:7]!=latest_month:continue
            if r["status"] not in ("observed","preliminary") or not r["value"]:continue
            y=int(r["period_end"][:4]);prev=lookup.get((r["period_start"][4:],r["period_end"][4:],y-1))
            # Monthly February leap/nonleap dates are a matched calendar month.
            if definitions[sid]["frequency"]=="monthly" and r["period_start"][5:7]=="02" and not prev:
                prev=next((x for x in rs if x["period_start"]==f"{y-1}-02-01" and x["value"]),None)
            if prev is None:continue
            a,b=float(r["value"]),float(prev["value"])
            trajectory.append(dict(series_id=sid,geography_id=g,period_start=r["period_start"],period_end=r["period_end"],
                prior_start=prev["period_start"],prior_end=prev["period_end"],value=r["value"],prior_value=prev["value"],
                unit=r["unit"],status=r["status"],prior_status=prev["status"],change=fmt(a-b),
                percent_change=fmt(pct(a,b)) if a>=0 and b>0 else "",observation_ids=";".join(ids(prev,r))))
    write(out/"rolling_trajectory.csv",list(trajectory[0]),trajectory)

    pv=[]
    for sector in ("res","com","ind","transport","all"):
        q0,q1=(win("epm_sales_"+sector,y) for y in (2025,2026))
        r0,r1=(win("epm_revenue_"+sector,y) for y in (2025,2026))
        p0,p1=100*r0/q0,100*r1/q1
        volume=(q1-q0)*(p0+p1)/200
        price=(p1-p0)*(q0+q1)/200
        parents=[window("epm_"+m+"_"+sector,y) for m in ("sales","revenue") for y in (2025,2026)]
        pv.append(dict(sector=sector,period_start="2026-01-01",period_end="2026-10-31",prior_start="2025-01-01",prior_end="2025-10-31",
            revenue_2025_usd_million=fmt(r0),revenue_2026_usd_million=fmt(r1),revenue_delta_usd_million=fmt(r1-r0),
            effective_price_2025_cents_kwh=fmt(p0),effective_price_2026_cents_kwh=fmt(p1),
            volume_effect_usd_million=fmt(volume),price_effect_usd_million=fmt(price),
            observation_ids=";".join(ids(*parents)),method="Symmetric midpoint: delta Q * mean P / 100; delta P * mean Q / 100. P=100*revenue/sales."))
    write(out/"price_volume.csv",list(pv[0]),pv)
    fuel=[]
    for y in range(2019,2027):
        for sid in ("crude_production","crude_imports","crude_exports","dry_gas","lng_exports"):
            rs=[get(sid,f"{y}-{m:02d}-01") for m in range(1,10)]
            total=sum(float(r["value"]) for r in rs)
            days=(date(y,10,1)-date(y,1,1)).days
            fuel.append(dict(series_id=sid,period_start=f"{y}-01-01",period_end=f"{y}-09-30",total=fmt(total),
               unit=rs[0]["unit"],daily_average=fmt(total/days),daily_average_unit=rs[0]["unit"]+"/day",days=days,
               status="derived",observation_ids=";".join(ids(*rs))))
    write(out/"fuel_ytd.csv",list(fuel[0]),fuel)
    f_ix={(r["series_id"],int(r["period_start"][:4])):r for r in fuel}
    fv=lambda s,y:float(f_ix[s,y]["total"])
    fd=lambda s,y:float(f_ix[s,y]["daily_average"])

    claims=[];transforms=[]
    def claim(cid,txt,parents,scope,uncertainty,method=None,evidence="observed"):
        parents=list(dict.fromkeys(parents));src=sorted({observations[i]["source_id"] for i in parents});tid=""
        if method:
            tid="ch08_"+cid
            transforms.append(dict(transform_id=tid,method=method,version="1",code_ref="research/v2026.12/CH-08/build.py",
                parent_observation_ids=";".join(parents),parameters_json="{}",notes="Matched exact intervals; no interpolation."))
        claims.append(dict(claim_id="CH08_"+cid,release_id=RELEASE,task_id=TASK,claim_text=txt,
            evidence_type="derived" if method else evidence,observation_ids=";".join(parents),source_ids=";".join(src),
            transform_id=tid,scope=scope,uncertainty=uncertainty,review_status="pending",review_note="Author source/computation review; maintainer review pending."))
    def wp(*ss,kind="YTD"):return ids(*(window(s,y,kind) for s in ss for y in (2025,2026)))
    claim("retail_sales",f"Jan–Oct 2026 US retail electricity sales reached {win('epm_sales_all',2026)/1000:,.1f} TWh ({yoy('epm_sales_all'):+.2f}% YoY); commercial {yoy('epm_sales_com'):+.2f}%, residential {yoy('epm_sales_res'):+.2f}%, industrial {yoy('epm_sales_ind'):+.2f}%.",
          wp(*["epm_sales_"+s for s in ("all","com","res","ind")]),"US retail sales, matched Jan–Oct","Preliminary 2026; commercial is not data-center-specific.","Matched-window percent changes")
    claim("commercial_scale",f"Rolling 12 months to Oct 2026 commercial sales {win('epm_sales_com',2026,'R12')/1000:,.1f} TWh exceeded residential {win('epm_sales_res',2026,'R12')/1000:,.1f} TWh.",
          ids(*(window("epm_sales_"+s,2026,"R12") for s in ("com","res"))),"US retail sales","Preliminary; customer class, not device-level usage.")
    total=pv[-1]
    claim("retail_cost",f"Jan–Oct electricity retail revenue rose from ${win('epm_revenue_all',2025)/1000:.3f}B to ${win('epm_revenue_all',2026)/1000:.3f}B; midpoint decomposition assigns ${float(total['price_effect_usd_million'])/1000:.1f}B to effective price and ${float(total['volume_effect_usd_million'])/1000:.1f}B to volume. Residential price reached {win('epm_price_res',2026):.2f} cents/kWh ({yoy('epm_price_res'):+.1f}%).",
          total["observation_ids"].split(";")+wp("epm_price_res"),"US retail electricity, nominal USD, Jan–Oct","Accounting decomposition, not causal attribution; weighted published prices rounded.","Symmetric midpoint decomposition; matched price growth")
    state_ids=ids(*(get("epm_state_"+k+"_"+s,f"{y}-10-01",geo="US-"+g) for g in ("CA","TX","VA","AZ","OH") for y in (2025,2026) for k,s in (("price","res"),("sales","com"))))
    claim("regional",f"October 2026 California residential price {val('epm_state_price_res','2026-10-01',geo='US-CA'):.2f} cents/kWh versus Texas {val('epm_state_price_res','2026-10-01',geo='US-TX'):.2f}; Virginia commercial sales {pct(val('epm_state_sales_com','2026-10-01',geo='US-VA'),val('epm_state_sales_com','2025-10-01',geo='US-VA')):+.1f}% YoY.",
          state_ids,"Selected US states; October matched month","Average realized retail price, not tariffs or bills; geographic/weather/customer mix differences.","Matched month levels and changes")
    gs=["coal","gas","nuclear","hydro","solar_utility","other_renewables","utility_total","all_solar"]
    claim("generation",f"Jan–Oct US utility-scale net generation reached {win('epm_generation_utility_total',2026)/1000:,.1f} TWh ({yoy('epm_generation_utility_total'):+.2f}%); gas {yoy('epm_generation_gas'):+.1f}%, coal {yoy('epm_generation_coal'):+.1f}%, total solar including small scale {yoy('epm_generation_all_solar'):+.1f}%.",
          wp(*["epm_generation_"+s for s in gs]),"US net generation, Jan–Oct","Utility total excludes small-scale PV; all-solar overlapping supplemental estimate.","Matched-window percent changes")
    cs=["total","solar_utility","wind","batteries","gas","coal"]
    claim("capacity",f"October 2026 utility-scale net summer capacity was {val('epm_capacity_total','2026-10-01')/1000:,.1f} GW; reported net YTD change {val('epm_capacity_total_change','2026-01-01','2026-10-31')/1000:+.1f} GW. Battery capacity was {val('epm_capacity_batteries','2026-10-01')/1000:.1f} GW, solar and wind net YTD additions/changes {val('epm_capacity_solar_utility_change','2026-01-01','2026-10-31')/1000:+.1f} and {val('epm_capacity_wind_change','2026-01-01','2026-10-31')/1000:+.1f} GW.",
          ids(*(get("epm_capacity_"+s,"2026-10-01") for s in cs),*(get("epm_capacity_"+s+"_change","2026-01-01","2026-10-31") for s in cs)),"US utility-scale summer capacity","MW not MWh; stored-energy duration, firm capacity and grid delivery not measured.","MW / 1000")
    fs=["crude_production","crude_imports","crude_exports","dry_gas","lng_exports"]
    claim("fuel_supply",f"Jan–Sep 2026 crude production averaged {fd('crude_production',2026)/1000:.2f} million bbl/day; gross crude imports {fd('crude_imports',2026)/1000:.2f} and exports {fd('crude_exports',2026)/1000:.2f} million bbl/day. Dry natural gas production {fv('dry_gas',2026)/1e6:.2f} Tcf; LNG exports {fv('lng_exports',2026)/1e6:.2f} Tcf.",
          [o for s in fs for y in (2025,2026) for o in f_ix[s,y]["observation_ids"].split(";")],"US matched Jan–Sep physical flows","Crude is not total petroleum; LNG is not all gas exports. Volume scale context, not gas balance.","Sum monthly flows; divide by actual days; unit conversion")
    fp=["MCOILWTICO","MCOILBRENTEU","gasoline","diesel","henry_hub"]
    claim("fuel_prices",f"November 2026 WTI ${val('MCOILWTICO','2026-11-01'):.2f}/bbl, Brent ${val('MCOILBRENTEU','2026-11-01',geo='EUROPE'):.2f}/bbl, US regular gasoline ${val('gasoline','2026-11-01'):.2f}/gal, diesel ${val('diesel','2026-11-01'):.3f}/gal, Henry Hub ${val('henry_hub','2026-11-01'):.2f}/MMBtu.",
          ids(*(get(s,f"{y}-11-01",geo="EUROPE" if s=="MCOILBRENTEU" else "US") for s in fp for y in (2025,2026))),"Monthly benchmark and retail prices","Nominal; spot and retail differ; no inferred cause.")
    claim("data_center_model","Berkeley Lab June 2026 update estimates US data-center electricity use at 192 TWh (4.7%) in 2024. Reference projections are 464 TWh in 2028 and 649 TWh in 2030, with compounded uncertainty range 521–843 TWh in 2030.",
          ids(get("dc_energy_historical","2024-01-01"),get("dc_share_historical","2024-01-01"),get("dc_energy_reference","2028-01-01"),get("dc_energy_reference","2030-01-01"),get("dc_energy_low","2030-01-01"),get("dc_energy_high","2030-01-01")),"US model estimates and scenarios","2024 is modeled historical, 2025 onward scenario; not actual 2026 use or a probability interval.",evidence="scenario")
    claim("queue","At end-2025, active US generation/storage interconnection requests totaled 2,061 GW. Of capacity requested in 2000–2020, 13% was online and 75% withdrawn by end-2025.",
          ids(*(get("queue_"+s,"2025-01-01") for s in ("total","gas","solar","wind","storage","cohort_online","cohort_withdrawn"))),"US transmission interconnection queue","Proposed project capacity, not actual buildout. Historical cohort not forecast.")
    claim("water","USGS 2020 lower-48 estimates: total withdrawals 259,533 million gal/day; thermoelectric freshwater withdrawals 59,889, freshwater consumption 2,359, freshwater plus saline withdrawals 78,629.",
          ids(*(get("water_"+s,"2020-01-01",geo="US lower 48") for s in ("total","thermo_fresh","thermo_consumed","thermo_all"))),"Lower 48 states; 2020 modeled estimate","2020 not current; livestock/aquaculture proxy years; withdrawal vs consumption distinct.")
    construct=["private_electric","private_data_center"]
    cpi=["CUSR0000SEHF01","CUSR0000SEHF02","CUSR0000SETB01","CPIENGSL"]
    claim("cross_chapter",f"October 2026 private electric-power construction was ${val(construct[0],'2026-10-01')/1000:.1f}B SAAR and private data-center construction ${val(construct[1],'2026-10-01')/1000:.1f}B SAAR. November CPI electricity {pct(val(cpi[0],'2026-11-01'),val(cpi[0],'2025-11-01')):+.1f}% YoY, piped gas {pct(val(cpi[1],'2026-11-01'),val(cpi[1],'2025-11-01')):+.1f}%, all energy {pct(val(cpi[3],'2026-11-01'),val(cpi[3],'2025-11-01')):+.1f}%.",
          ids(*(get(s,f"{y}-10-01") for s in construct for y in (2025,2026)),*(get(s,f"{y}-11-01") for s in cpi for y in (2025,2026))),
          "Accepted CH-06 BLS energy CPI and CH-07 Census construction","CPI not EIA realized rates; construction nominal SAAR, not physical output or actual monthly dollars. No causal link.","Matched-month CPI changes and USD unit conversion")
    for name,records in [("series.csv",definitions.values()),("sources.csv",sources.values()),("observations.csv",observations.values()),("claims.csv",claims),("transforms.csv",transforms)]:
        write(bundle/name,vintage.SCHEMAS[name],records)
    (bundle/"preflight.json").write_text(json.dumps(dict(schema_version=1,release_id=RELEASE,chapter=TASK,mode="real",
        approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/11",series=list(resolved.values())),indent=2)+"\n")
    draw_charts(out,by,get,window,pv,f_ix)
    vintage.validate_bundle(bundle);snap=vintage.freeze(bundle,out/"snapshots");vintage.verify(snap)
    print(f"{len(definitions)} definitions; {len(observations)} observations; {len(sources)} sources; {len(claims)} claims")
    for c in claims:print(c["claim_text"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
