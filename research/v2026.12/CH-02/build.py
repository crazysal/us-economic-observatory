"""Build the chapter evidence bundle, rolling table and standalone SVG figures."""
from __future__ import annotations

import argparse
import csv
import json
from datetime import date, datetime, time, timezone
from pathlib import Path
from shutil import copyfile
from zoneinfo import ZoneInfo
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools.vintage import SCHEMAS, freeze, validate_bundle, verify
from charts import draw_charts

RELEASE = "v2026.12"
CONTRACT_FREQ = {"census_year": "irregular", "point": "irregular",
                 "ay_label": "irregular", "cap_year": "irregular"}
RIGHTS = {
    "Census": "https://www.census.gov/about/policies/privacy/data_protection.html",
    "CDC/NCHS": "https://www.cdc.gov/other/agencymaterials.html",
    "NCES": "https://nces.ed.gov/help/web_policies.asp",
    "IIE": "https://opendoorsdata.org/faq/",
    "The PIE News": "https://thepienews.com/11-charts-that-explain-the-latest-us-international-student-data/",
    "State Department": "https://www.state.gov/website-policies/",
    "USCIS": "https://www.uscis.gov/website-policies",
    "DOL/OFLC": "https://www.dol.gov/general/aboutdol/copyright",
    "ICE": "https://www.ice.gov/about-ice/website-policies",
}


def write(path, fields, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields.split(",") if isinstance(fields, str) else fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def period(freq, label):
    if freq == "point":
        return label, label
    year = int(label)
    if freq == "annual":
        return f"{year}-01-01", f"{year}-12-31"
    if freq in {"census_year", "academic_year", "ay_label"}:
        return f"{year-1}-07-01", f"{year}-06-30"
    if freq in {"fiscal_year", "cap_year"}:
        return f"{year-1}-10-01", f"{year}-09-30"
    raise ValueError(freq)


def oid(sid, label):
    return f"{sid}.{label}"


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    bundle = out / "bundle"
    bundle.mkdir()
    copyfile(ROOT / "config/runs/v2026.12.json", bundle / "run.json")
    data = json.loads((HERE / "inputs.json").read_text())
    definitions, sources, obs, resolved = [], [], [], []
    panel, indexed = {}, {}
    for sid, m in data["metrics"].items():
        entries = [(key, label, value) for key, vals in m["values"].items() for label, value in vals.items()]
        dates = [period(m["frequency"], label) for _, label, _ in entries]
        pub = data["sources"][entries[0][0]]["publisher"]
        freq = CONTRACT_FREQ.get(m["frequency"], m["frequency"])
        rights = "reference_only" if pub in {"IIE", "The PIE News"} else "permitted"
        d = dict(series_id=sid, definition_version="1", concept=m["name"], publisher=pub,
                 series_code=m["selector"], frequency=freq, unit=m["unit"], scale=str(m["scale"]),
                 seasonal_adjustment="NSA", price_basis="not applicable", geography_scope=m["geography"],
                 period_type=m["kind"], aggregation_rule="none; chapter-defined comparisons",
                 revision_policy="Freeze source-specific vintage; preserve future revisions separately.",
                 start_date=min(a for a,b in dates), end_date=max(b for a,b in dates), break_note=m["notes"])
        definitions.append(d)
        for key, label, value in sorted(entries,key=lambda e:e[1]):
            source = data["sources"][key]
            source_id = f"src_{sid}_{key}"
            if not any(s["source_id"] == source_id for s in sources):
                available = source["available_at"] or datetime.combine(date.fromisoformat(source["date"]),time(23,59,59),ZoneInfo("America/New_York")).astimezone(timezone.utc).isoformat()
                sources.append(dict(source_id=source_id, release_id=RELEASE, publisher=pub, title=source["title"],
                    series_code=m["selector"], source_url=source["url"], data_access_url=source["url"],
                    frequency=freq, unit=m["unit"], scale=str(m["scale"]), geography=m["geography"],
                    seasonal_adjustment="NSA", price_basis="not applicable", data_vintage=source["vintage"],
                    release_date=source["date"], available_at_utc=available,
                    availability_ref=source.get("availability_url",source["url"]),
                    retrieved_at_utc=data["retrieved_at"], source_status=source["status"],
                    redistribution_status=rights, raw_ref=source["url"], notes=source["notes"]))
            start,end = period(m["frequency"],label)
            row = dict(observation_id=oid(sid,label), release_id=RELEASE, series_id=sid,definition_version="1",
                geography_id=m["geography"],period_start=start,period_end=end,period_type=m["kind"],
                value=str(value),unit=m["unit"],scale=str(m["scale"]),seasonal_adjustment="NSA",
                price_basis="not applicable",status=source["status"],release_date=source["date"],
                vintage=source["vintage"],source_id=source_id,raw_ref=source["url"],notes=m["notes"])
            obs.append(row)
            indexed[sid,label]=row
            panel.setdefault(sid,{})[label]=value
        first=data["sources"][entries[-1][0]]
        resolved.append(dict(series_id=sid,definition_version="1",source_key=pub,
            selector=m["selector"],geographies=[m["geography"]],redistribution_status=rights,
            vintage_strategy="Publisher release or conservatively observed as-of retrieval; see each source row. Freeze selected facts, not raw publisher assets.",
            coverage_note=m["notes"],definition_evidence_url=first["url"],
            vintage_evidence_url=first.get("availability_url",first["url"]),rights_evidence_url=RIGHTS[pub]))
    pf=dict(schema_version=1, release_id=RELEASE, chapter="CH-02", mode="real", approval_status="approved",
            approval_ref="https://github.com/crazysal/us-economic-observatory/issues/5", series=resolved)
    (bundle/"preflight.json").write_text(json.dumps(pf,indent=2,ensure_ascii=False)+"\n")
    for f,rows in [("series.csv",definitions),("sources.csv",sources),("observations.csv",obs)]:
        write(bundle/f,SCHEMAS[f],rows)

    # Annual end-year columns align visually only, never imply matching cohorts or calendars.
    # A missing year stays blank; no adjacent-observation growth over a gap.
    def val(s,y): return panel[s].get(str(y))
    def pct(a,b): return 100*(a/b-1) if a is not None and b is not None and a>0 and b>0 else None
    def fmt(x): return "" if x is None else f"{x:.2f}"
    table=[]
    for sid,m in data["metrics"].items():
        periods=sorted(panel[sid]); latest=periods[-1]
        by_year={int(label[:4]):(label,value) for label,value in panel[sid].items()}
        if len(by_year)!=len(periods):
            raise ValueError(f"Multiple observations in one annual display column: {sid}")
        last=int(latest[:4]); prev=last-1
        def annual(y):return by_year.get(y,("",None))[1]
        values={str(y):annual(y) for y in range(2010,2027)}
        eligible=m["kind"] in {"stock","flow"} and sid not in {"natural_change_m","net_migration_m","natural_change","net_migration","population_change"}
        a,b=annual(last),annual(prev)
        broken=lambda base: sid.startswith("hcap_") and base<2025<=last
        broken_od=lambda base: sid.startswith("od_") and last>=2024 and 2021<=base<=2023
        # Point-in-time comparisons require the same month/day (April census base is distinct).
        matched=lambda base: m["frequency"]!="point" or (base in by_year and by_year[base][0][4:]==latest[4:])
        good=lambda base: eligible and matched(base) and not broken(base) and not broken_od(base)
        table.append(dict(series_id=sid,concept=m["name"],unit=m["unit"],period_basis=m["frequency"],
            latest_period=latest,latest_status=indexed[sid,latest]["status"],**values,
            yoy_pct=fmt(pct(a,b)) if good(prev) else "",
            since_2019_pct=fmt(pct(a,annual(2019))) if good(2019) else "",
            since_2022_pct=fmt(pct(a,annual(2022))) if good(2022) else "",
            five_year_pct=fmt(pct(a,annual(last-5))) if good(last-5) else "",
            latest_source_id=indexed[sid,latest]["source_id"],notes=m["notes"]))
    active={int(y):v-panel["od_opt"][y] for y,v in panel["od_total"].items()}
    table.append(dict(series_id="od_enrolled_ex_opt",concept="Enrolled international students excluding OPT (derived)",
        unit="persons",period_basis="ay_label",latest_period="2026",latest_status="derived",
        **{str(y):active.get(y) for y in range(2010,2027)},yoy_pct=fmt(pct(active[2026],active[2025])),
        since_2019_pct=fmt(pct(active[2026],active[2019])),since_2022_pct="",five_year_pct="",
        latest_source_id="src_od_total_od26;src_od_opt_od26",
        notes="Open Doors total minus OPT; see ch02_enrollment claim and tr_enrollment. 2020/21–2022/23 coverage differs."))
    write(out/"rolling_trajectory.csv",list(table[0]),table)

    claims,transforms=[],[]
    def claim(key,message,parents,method=None,uncertainty="Publisher estimates or administrative statistics; subject to revision."):
        refs=[oid(s,str(y)) for s,y in parents]
        srcs=sorted({indexed[s,str(y)]["source_id"] for s,y in parents})
        tid=f"tr_{key}" if method else ""
        if method:
            transforms.append(dict(transform_id=tid,method=method,version="1",code_ref="research/v2026.12/CH-02/build.py",
                parent_observation_ids=";".join(refs),parameters_json=json.dumps({"chapter":"CH-02","comparison":"same source definitions and specified periods"})))
        claims.append(dict(claim_id="ch02_"+key,release_id=RELEASE,task_id="CH-02",claim_text=message,
            evidence_type="derived" if method else "observed",observation_ids=";".join(refs),source_ids=";".join(srcs),
            transform_id=tid,scope="United States unless origin or state specified",uncertainty=uncertainty,review_status="pending",
            review_note="Author prepared; independent maintainer review pending."))
    def change(s,a,b): return pct(val(s,a),val(s,b))
    claim("population","July 2025–June 2026 population gain was 507,881 (+0.15%); natural increase 536,225 and net international migration −28,344.",
          [(s,2026) for s in ("population_change","population_growth","natural_change","net_migration")])
    claim("aging",f"From April 2020 to July 2025, ages 65+ grew {pct(panel['age_65plus']['2025-07-01'],panel['age_65plus']['2020-04-01']):.1f}%, versus {pct(panel['age_u18']['2025-07-01'],panel['age_u18']['2020-04-01']):.1f}% for children.",
          [(s,y) for s in ("age_65plus","age_u18") for y in ("2020-04-01","2025-07-01")],"percentage change","Vintage 2025 age estimates; do not splice with Vintage 2026 national totals.")
    claim("fertility",f"Calendar-year births changed {change('births',2025,2019):.1f}% from 2019 to 2025; fertility declined from {val('fertility',2019)} to {val('fertility',2025)} births per 1,000 females ages 15–44.",
          [(s,y) for s in ("births","fertility") for y in (2019,2025)],"percentage change")
    active=lambda y: val("od_total",y)-val("od_opt",y)
    claim("enrollment",f"AY2025/26 international total {val('od_total',2026):,} ({change('od_total',2026,2025):+.1f}% YoY); enrolled excluding OPT {active(2026):,} ({pct(active(2026),active(2025)):+.1f}%); new {val('od_new',2026):,} ({change('od_new',2026,2025):+.1f}%); OPT {val('od_opt',2026):,} ({change('od_opt',2026,2025):+.1f}%).",
          [(s,y) for s in ("od_total","od_opt","od_new") for y in (2025,2026)],"subtraction and matched academic-year change",
          "Enrollment excluding OPT is not a verified physical classroom count or number employed.")
    claim("degree",f"Graduate enrollment {change('od_grad',2026,2025):+.1f}% YoY; master's −22%, doctoral +3% (rounded publisher rates).",
          [("od_grad",2025),("od_grad",2026),("od_masters_change",2026),("od_doctoral_change",2026)],"matched academic-year change",
          "Exact master's and doctoral totals not verified from accessible primary table.")
    claim("degree_counts","Secondary reports of Open Doors give 237,655 master's and 158,152 doctoral students in AY2025/26.",
          [("od_masters",2026),("od_doctoral",2026)],None,"Corroborated by Higher Ed Dive; exact primary academic-level table not acquired. Rounded primary growth rates kept separately.")
    claim("origin",f"India {change('od_india',2026,2025):+.1f}% and China {change('od_china',2026,2025):+.1f}%; together {100*(val('od_india',2026)+val('od_china',2026))/val('od_total',2026):.1f}% of total in AY2025/26.",
          [(s,y) for s in ("od_india","od_china") for y in (2025,2026)]+[("od_total",2026)],"matched academic-year change and share")
    claim("snapshot","Fall 2026 responding institutions report new −15%, graduate −15%, total −9%, undergraduate −3%, OPT −6%.",
          [(s,"2026-11-16") for s in ("fall_new","fall_grad","fall_total","fall_ug","fall_opt")],None,
          "Preliminary 809-institution survey; not extrapolated nationwide or chained to Open Doors.")
    claim("awards",f"IPEDS provisional total awards grew {change('nces_awards',2025,2024):.1f}% and nonresident awards {change('nces_nonresident',2025,2024):.1f}% between AY2023/24 and 2024/25.",
          [(s,y) for s in ("nces_awards","nces_nonresident") for y in (2024,2025)],"same-definition provisional awards comparison","Includes certificates, not individual graduates or IIE students.")
    claim("hcap",f"Eligible cap registrations fell {change('hcap_eligible',2026,2025):.1f}% from FY2025 to FY2026; approximate unique beneficiaries fell {change('hcap_beneficiaries',2026,2025):.1f}%.",
          [(s,y) for s in ("hcap_eligible","hcap_beneficiaries") for y in (2025,2026)],"matched cap-year change",
          "FY2025 beneficiary-centric methodology breaks earlier comparability. Not a conversion rate or petition approval.")
    claim("perm",f"FY2026 PERM receipts {change('perm_received',2026,2025):+.1f}% YoY; certifications {change('perm_certified',2026,2025):+.1f}%; ending pending 90,121.",
          [(s,y) for s in ("perm_received","perm_certified") for y in (2025,2026)]+[("perm_pending","2026-09-30")],"matched fiscal-year change","Different filing and decision cohorts; not employment-based green card grants.")
    claim("processing","PERM analyst review averaged 300, 315 and 360 calendar days over last 30, 90 and 180 days as of Nov 30 2026.",
          [(f"perm_days_{n}","2026-11-30") for n in (30,90,180)],None,"Not full end-to-end PERM processing duration (excludes prevailing wage and recruitment).")
    write(bundle/"claims.csv",SCHEMAS["claims.csv"],claims)
    write(bundle/"transforms.csv",SCHEMAS["transforms.csv"],transforms)
    b=validate_bundle(bundle)
    snap=freeze(bundle,out/"snapshots")
    verify(snap)
    draw_charts(out,panel)
    print(f"{len(b.series)} series; {len(b.observations)} observations; {len(b.claims)} claims; {len(b.transforms)} claim transforms")
    print("Bundle validated, frozen and verified:",snap)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
