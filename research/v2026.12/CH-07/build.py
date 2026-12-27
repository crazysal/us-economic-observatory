"""CH-07: frozen investment, capacity, business dynamics, and calendarized issuer facts."""
from __future__ import annotations
import argparse
import calendar
import csv
import json
import subprocess
import sys
import tempfile
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from shutil import copyfile
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RELEASE, TASK = "v2026.12", "CH-07"
DATA = ROOT / "data/processed" / RELEASE / TASK
sys.path.insert(0, str(ROOT))
from tools import vintage
from charts import draw_charts

BEA = "U.S. Bureau of Economic Analysis"
FED = "Board of Governors of the Federal Reserve System (US)"
CENSUS = "U.S. Census Bureau"
BLS = "U.S. Bureau of Labor Statistics"
SEC_RIGHTS = "https://www.sec.gov/files/about/webmaster-faq.htm"
RIGHTS = {BEA:"https://www.bea.gov/help/faq/145", FED:"https://www.federalreserve.gov/disclaimer.htm",
          CENSUS:"https://www.census.gov/about/policies/citation.html", BLS:"https://www.bls.gov/bls/linksite.htm"}
BEA_RELEASE = "https://www.bea.gov/index.php/news/2026/gdp-third-estimate-industries-corporate-profits-state-gdp-and-state-personal-income-3rd"
FED_RELEASE = "https://www.federalreserve.gov/releases/G17/20261216/g17.pdf"
CONSTRUCTION = "https://www.census.gov/construction/c30/current/"
DETAIL = "https://www.census.gov/construction/c30/pdf/privsa.pdf"
BED = "https://www.bls.gov/news.release/archives/cewbd_10282026.htm"
BFS = "https://www.census.gov/newsroom/press-releases/2026/business-formation-statistics-dec11.html"
M3 = "https://www.census.gov/manufacturing/m3/adv/current/index.html"
OCT, NOV, Q3 = "2026-10-01", "2026-11-01", "2026-07-01"
ISSUERS = ("AMZN","GOOG","META","MSFT")
MONEY = ("capex","ocf","revenue","operating_income","net_income","depreciation","finance_lease_principal","finance_lease_assets")

def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields.split(",") if isinstance(fields,str) else fields, lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)

def shift(p,n):
    d=date.fromisoformat(p);m=d.year*12+d.month-1+n
    return f"{m//12:04d}-{m%12+1:02d}-01"

def end(p,n=1):
    return (date.fromisoformat(shift(p,n))-timedelta(days=1)).isoformat()

def pct(a,b):
    return 100*(a/b-1) if a is not None and b is not None and b>0 else None

def fmt(v):
    return "" if v is None else f"{v:.6f}"

def utc(stamp,zone):
    return stamp.replace(tzinfo=ZoneInfo(zone)).astimezone(timezone.utc).isoformat()

def parent_rows():
    """Rebuild and verify source packs, copy exact definitions/observations/sources."""
    selection=json.loads((HERE/"shared_series.json").read_text())
    for chapter, codes in selection.items():
        source=ROOT/"research"/RELEASE/chapter
        with tempfile.TemporaryDirectory(prefix="ueo-ch07-parent-") as tmp:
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
    meta=json.loads((HERE/"fred_metadata.json").read_text());fetched=meta["retrieved_at"]
    filings=json.loads((HERE/"issuer_filings.json").read_text()); corp_fetched=filings["retrieved_at"]
    definitions={};observations={};sources={};resolved={};shared={}
    for chapter,ds,os,ss,ps in parent_rows():
        for d in ds:
            sid=d["series_id"]
            if sid in definitions:raise ValueError(f"duplicate shared series {sid}")
            definitions[sid]=d;shared[sid]=chapter
        for r in os: observations[r["observation_id"]]=r
        for r in ss:
            if r["source_id"] in sources and sources[r["source_id"]]!=r: raise ValueError("shared source conflict")
            sources[r["source_id"]]=r
        for r in ps:
            copy=dict(r);copy["coverage_note"]+=f" Exact accepted {chapter} bundle reused; original observation/source IDs retained."
            resolved[r["series_id"]]=copy

    def define(sid,concept,publisher,selector,freq,unit,scale,adj,price,geo,kind,rule,start,finish,url,archive,note,rights="permitted"):
        if sid in definitions:raise ValueError(f"duplicate definition {sid}")
        definitions[sid]=dict(series_id=sid,definition_version="1",concept=concept,publisher=publisher,series_code=selector,
            frequency=freq,unit=unit,scale=str(scale),seasonal_adjustment=adj,price_basis=price,geography_scope=geo,period_type=kind,
            aggregation_rule=rule,revision_policy="Freeze December 2026 displayed or dated filing vintage; later restatements in new release",
            start_date=start,end_date=finish,comparable_to="",break_note=note)
        resolved[sid]=dict(series_id=sid,definition_version="1",source_key=publisher,selector=selector,geographies=[geo],
            redistribution_status=rights,vintage_strategy="Dated publisher release/display or SEC filing index; reference only for issuer documents",
            coverage_note=note,definition_evidence_url=url,vintage_evidence_url=archive,rights_evidence_url=RIGHTS.get(publisher,SEC_RIGHTS))

    def add(sid,start,finish,value,status,day,available,url,archive,key,note,retrieved=fetched,obsnote=""):
        d=definitions[sid];srcid=f"ch07_{sid}_{key}_{status}";vintage_name=day+" as-published/displayed"
        s=dict(source_id=srcid,release_id=RELEASE,publisher=d["publisher"],title=d["concept"],series_code=d["series_code"],
            source_url=url,data_access_url=url,frequency=d["frequency"],unit=d["unit"],scale=d["scale"],geography=d["geography_scope"],
            seasonal_adjustment=d["seasonal_adjustment"],price_basis=d["price_basis"],data_vintage=vintage_name,release_date=day,
            available_at_utc=available,availability_ref=archive,retrieved_at_utc=retrieved,source_status=status,
            redistribution_status=resolved[sid]["redistribution_status"],raw_ref=url,sha256="",notes=note)
        if srcid in sources and sources[srcid]!=s:raise ValueError(f"inconsistent source {srcid}")
        sources[srcid]=s;oid=f"{sid}.{start}.{finish}"
        if oid in observations:raise ValueError(f"duplicate {oid}")
        observations[oid]=dict(observation_id=oid,release_id=RELEASE,series_id=sid,definition_version="1",geography_id=d["geography_scope"],
            period_start=start,period_end=finish,period_type=d["period_type"],value=value,unit=d["unit"],scale=d["scale"],
            seasonal_adjustment=d["seasonal_adjustment"],price_basis=d["price_basis"],status=status,release_date=day,
            vintage=vintage_name,source_id=srcid,raw_ref=url,transform_id="",notes=obsnote)
        return oid

    rows=read(DATA/"panel.csv");dates=[r["period_start"] for r in rows]
    if set(rows[0])!={"period_start",*meta["fred"]} or dates!=sorted(set(dates)) or any(shift(a,1)!=b for a,b in zip(dates,dates[1:])):
        raise ValueError("invalid frozen monthly/quarterly panel")
    for sid,m in meta["fred"].items():
        pub=m["Source"];freq=m["Frequency"].lower();n=3 if freq=="quarterly" else 1
        first,last=m["Date Range"].split(" to ");stamp=datetime.strptime(m["Last Updated"].rsplit(" ",1)[0],"%Y-%m-%d %I:%M %p")
        day=stamp.date().isoformat();available=utc(stamp,"America/Chicago");url=f"https://fred.stlouisfed.org/data/{sid}"
        adj="SAAR" if "Annual Rate" in m["Seasonal Adjustment"] else "SA"
        kind="flow_rate" if adj=="SAAR" else "index" if "Index" in m["Units"] else "rate" if m["Units"]=="Percent" else "flow"
        if pub==BEA:
            unit,scale,price="billion USD",1,"current USD" if sid=="PNFI" else "chain 2017 USD"
            note="BEA domestic private fixed investment, annualized quarterly level. Chained-dollar components are not additive. Information processing equipment and software overlaps equipment and IP products."
            archive=BEA_RELEASE
        elif pub==FED:
            unit,scale,price=m["Units"],1,"not applicable"
            note="Federal Reserve G.17 physical output index (2022 output=100), capacity in corresponding output-index units or utilization rate. Capacity utilization is output relative to estimated capacity; not payroll or nominal sales."
            archive=FED_RELEASE
        elif m["Release"]=="Construction Spending":
            unit,scale,price="USD million",1000000,"nominal"
            note="Value of construction put in place, nominal SAAR; not actual monthly spending, equipment purchases, starts or asset values. Private manufacturing is inside private nonresidential and total."
            archive=CONSTRUCTION
        elif m["Release"]=="Business Formation Statistics":
            unit,scale,price="applications",1,"not applicable"
            note="EIN applications; high-propensity subset indicates likelihood of payroll formation, not actual business births. Information is a subset."
            archive=BFS
        else:
            unit,scale,price="USD million",1000000,"nominal"
            note="Manufacturers' new orders, actual monthly nominal flow SA, not shipments, fixed investment or annualized rate; core capital goods exclude defense and aircraft."
            archive=M3
        rule="Mean of complete periods; do not sum annualized flows" if kind=="flow_rate" else "Matched levels; sum complete flow windows only" if kind=="flow" else "Matched levels; do not sum indexes or rates"
        define(sid,m["Title"],pub,sid,freq,unit,scale,adj,price,"US",kind,rule,max(first,dates[0]),end(last,n),url,archive,note)
        for r in rows:
            p=r["period_start"]
            if p>last or p<first or (n==3 and (int(p[5:7])-1)%3):continue
            if not r[sid]:raise ValueError(f"missing expected {sid} {p}")
            recent=p>=shift(last,-(6 if pub==BEA or pub==FED else 2 if archive==CONSTRUCTION else 1))
            add(sid,p,end(p,n),r[sid],"preliminary" if recent else "observed",day,available,url,archive,day,note)

    detail=read(HERE/"detail_construction.csv")
    detail_note="Census detailed private construction, December 1 October 2026 table (USD million SAAR). Only six displayed dates; intervening months not available in captured table. Data center and other office subtypes nested within private office. Buildings/infrastructure, not servers and equipment."
    labels={"private_office":"Office","private_general_office":"Office: General","private_data_center":"Office: Data center",
            "private_financial_office":"Office: Financial","private_computer_electronic_electrical_manufacturing":"Manufacturing: Computer/electronic/electrical",
            "private_power":"Power (inc. Gas and Oil)","private_electric":"Power: Electric"}
    for sid,label in labels.items():
        define(sid,"Private construction: "+label,CENSUS,"VIP private SA table: "+label,"monthly","USD million",1000000,"SAAR","nominal","US","flow_rate",
                "Matched levels; not summed","2025-10-01","2026-10-31",DETAIL,CONSTRUCTION,detail_note)
        for r in detail:
            p=r["period_start"];status="preliminary" if p>= "2026-08-01" else "observed"
            add(sid,p,end(p),r[sid],status,"2026-12-01","2026-12-01T15:00:00+00:00",DETAIL,CONSTRUCTION,"2026-12-01",detail_note)
    bed=read(HERE/"bed_table8.csv");bednote="BLS BED table 8, private-sector establishments; births/deaths are longitudinal payroll-based not EIN applications. Deaths unavailable latest three quarters by design. Thousands, seasonally adjusted."
    for sid,label in [("births_thousands","Number of establishments: births"),("deaths_thousands","Number of establishments: deaths"),("jobs_births_thousands","Employment: births"),("jobs_deaths_thousands","Employment: deaths")]:
        key="bed_"+sid;unit="thousand establishments" if sid in ("births_thousands","deaths_thousands") else "thousand jobs"
        define(key,label,BLS,"BED table 8 "+label,"quarterly",unit,1000,"SA","not applicable","US","flow","Quarterly flow; complete windows only",bed[0]["period_start"],end(bed[-1]["period_start"],3),BED,BED,bednote)
        for r in bed:
            p=r["period_start"];val=r[sid];status="unavailable" if not val else "observed"
            add(key,p,end(p,3),val,status,"2026-10-28","2026-10-28T14:00:00+00:00",BED,BED,"2026-10-28",bednote,obsnote="Deaths not yet available; BLS table 8 footnote 1." if not val else "")

    # Consolidated issuer statement lines, transcribed in USD millions. Keep
    # reported fiscal intervals (including overlapping FY / H1) as atomic observations.
    # Calendar YTD is *derived*, never treat a fiscal YTD as January–September.
    raw=read(HERE/"issuer_periods.csv");points=read(HERE/"issuer_points.csv")
    corp_specs=defaultdict(list)
    company_names={"AMZN":"Amazon.com, Inc.","GOOG":"Alphabet Inc.","META":"Meta Platforms, Inc. (formerly Facebook)","MSFT":"Microsoft Corporation"}
    for r in raw:
        co=r["issuer"]
        for metric in MONEY:
            if r[metric]=="" :continue
            key=metric
            if co=="META" and metric=="capex" and r["period_start"]<"2021":key="capex_net_legacy"
            corp_specs[(co,key)].append((r["filing"],r["period_start"],r["period_end"],r[metric],""))
    for r in points:
        corp_specs[(r["issuer"],r["metric"])].append((r["filing"],r["period_end"],r["period_end"],r["value"],r["note"]+"; exact selector: "+r["selector"]))
    selectors={
        "capex":"Cash flow statement: purchases/additions of property and equipment (positive outflow magnitude)",
        "capex_net_legacy":"Cash flow statement: purchases of property and equipment, net (positive outflow magnitude)",
        "ocf":"Cash flow statement: net cash from operating activities",
        "revenue":"Income statement: consolidated total revenue/net sales",
        "operating_income":"Income statement: consolidated operating income",
        "net_income":"Income statement: consolidated net income (loss)",
        "depreciation":"Cash flow statement: disclosed depreciation-related reconciliation line",
        "finance_lease_principal":"Cash flow statement or lease note: financing cash flows / principal payments on finance leases (positive magnitude)",
        "finance_lease_assets":"Lease note/supplemental cash flow: assets obtained under finance leases (noncash additions; Amazon net of remeasurements/modifications)",
    }
    dep_notes={"AMZN":"D&A of PP&E and capitalized content costs, operating lease assets and other (broader than PP&E depreciation).",
        "GOOG":"Depreciation and impairment of PP&E through 2023; depreciation of PP&E 2024 onward.",
        "META":"Cash flow reconciliation depreciation and amortization.",
        "MSFT":"Depreciation, amortization and other. Later comparative reclassifications: FY24/FY25 and Sep 2025 lines may differ by vintage; not a pure physical depreciation measure."}
    corp_ix={}
    for (co,metric),facts in sorted(corp_specs.items()):
        sid=f"issuer_{co.lower()}_{metric}";pub=company_names[co]
        ispoint=metric not in MONEY and metric!="capex_net_legacy"
        geo="US" if metric=="headcount_us" else "global consolidated"
        unit="people" if metric.startswith("headcount") else "USD million";scale=1 if unit=="people" else 1000000
        pnote=dep_notes[co] if metric=="depreciation" else "Legacy Meta filing labels purchases net; not strictly gross; never relabel as gross." if metric=="capex_net_legacy" else "Worldwide consolidated company values; not US domestic investment, US payrolls or AI-only spend. Finance lease principal is cash settlement; noncash assets are different from cash purchases."
        if ispoint:pnote="Issuer reported stock at exact period end; not a flow. Refer to observation notes for exact selector and worker/asset definition."
        selector=selectors.get(metric,next((r["selector"] for r in points if r["issuer"]==co and r["metric"]==metric),metric))
        ff=filings["filings"][max(facts,key=lambda f:f[2])[0]]
        define(sid,f"{co}: {metric.replace('_',' ')}",pub,selector,"irregular",unit,scale,"NSA","not applicable" if unit=="people" else "nominal",geo,"stock" if ispoint else "flow",
            "Point-in-time only; never sum stocks" if ispoint else "Add only disjoint matched intervals; FY minus first half plus September quarter for MSFT",
            min(x[1] for x in facts),max(x[2] for x in facts),ff["url"],ff["index"],pnote,"reference_only")
        for filing,p,e,value,note in facts:
            f=filings["filings"][filing];day=f["filing_date"]
            # Conservative public-availability bound: end of filing/release day ET;
            # exact EDGAR acceptance time separately retained in issuer_filings.json.
            available=utc(datetime.fromisoformat(day)+timedelta(days=1),"America/New_York")
            oid=add(sid,p,e,value,"observed",day,available,f["url"],f["index"],filing,pnote,corp_fetched,note)
            corp_ix[co,metric,p,e]=oid

    idx={(r["series_id"],r["period_start"],r["period_end"]):r for r in observations.values()}
    macro_ix={(r["series_id"],r["period_start"]):r for r in observations.values() if not r["series_id"].startswith("issuer_")}
    def v(s,p):
        r=macro_ix.get((s,p));return float(r["value"]) if r and r["value"] else None
    def change(s,p,b):return pct(v(s,p),v(s,b))
    def obs(s,p):return macro_ix[s,p]["observation_id"]
    # Exact contract-compatible rows for reuse; no re-fetch of accepted sources.
    trajectory=[]
    for s,d in definitions.items():
        if s.startswith("issuer_"):continue
        candidates=sorted((p,o) for (sid,p),o in macro_ix.items() if sid==s and o["value"])
        if not candidates:continue
        latest,o=candidates[-1];month=latest[5:7]
        r=dict(series_id=s,unit=d["unit"],adjustment=d["seasonal_adjustment"],price_basis=d["price_basis"],latest_period=latest,latest_status=o["status"],latest_value=o["value"])
        for y in range(2019,2027):r[f"matched_{y}"]=fmt(v(s,f"{y}-{month}-01"))
        r.update(yoy_pct=fmt(change(s,latest,shift(latest,-12))) if d["period_type"]!="rate" else "",
                 change_2019_pct=fmt(change(s,latest,f"2019-{month}-01")) if d["period_type"]!="rate" else "",
                 change_2022_pct=fmt(change(s,latest,f"2022-{month}-01")) if d["period_type"]!="rate" else "",
                 yoy_pp=fmt(v(s,latest)-v(s,shift(latest,-12))) if d["period_type"]=="rate" and v(s,shift(latest,-12)) is not None else "",
                 observation_id=o["observation_id"])
        trajectory.append(r)
    write(out/"rolling_trajectory.csv",list(trajectory[0]),trajectory)

    calc={};calendar_rows=[]
    def result(co,y,metric,value,parents,formula,note=""):
        calc[co,y,metric]=(value,parents)
        calendar_rows.append(dict(issuer=co,year=y,period_start=f"{y}-01-01",period_end=f"{y}-09-30",metric=metric,
             value=fmt(value),unit="percent" if metric.endswith("_pct") else "USD million",formula=formula,observation_ids=";".join(dict.fromkeys(parents)),note=note))
    def issuer_fact(co,metric,p,e):
        if co=="META" and metric=="capex" and p<"2021":metric="capex_net_legacy"
        oid=corp_ix.get((co,metric,p,e))
        return (float(observations[oid]["value"]),oid) if oid else (None,None)
    for y in range(2019,2027):
        for co in ISSUERS:
            for metric in MONEY:
                if co=="MSFT":
                    intervals=[(f"{y-1}-07-01",f"{y}-06-30"),(f"{y-1}-07-01",f"{y-1}-12-31"),(f"{y}-07-01",f"{y}-09-30")]
                    vals=[issuer_fact(co,metric,p,e) for p,e in intervals]
                    if any(x[0] is None for x in vals):continue
                    value=vals[0][0]-vals[1][0]+vals[2][0];parents=[x[1] for x in vals];formula="FY June - prior July-Dec half + July-Sep quarter"
                else:
                    value,oid=issuer_fact(co,metric,f"{y}-01-01",f"{y}-09-30")
                    if oid is None:continue
                    parents=[oid];formula="reported nine months"
                note="Meta 2019–20 uses net PP&E label, not strictly gross." if co=="META" and metric=="capex" and y<2021 else dep_notes[co] if metric=="depreciation" else ""
                result(co,y,metric,value,parents,formula,note)
            c,oc,r,op=[calc[co,y,m] for m in ("capex","ocf","revenue","operating_income")]
            result(co,y,"fcf_proxy",oc[0]-c[0],oc[1]+c[1],"operating cash flow - reported cash PP&E","Not issuer-reported FCF; excludes asset sales and finance-lease payments; Meta 2019–20 net label.")
            result(co,y,"capex_revenue_pct",100*c[0]/r[0],c[1]+r[1],"100 * cash PP&E / revenue")
            result(co,y,"operating_margin_pct",100*op[0]/r[0],op[1]+r[1],"100 * operating income / revenue")
            result(co,y,"capex_ocf_pct",100*c[0]/oc[0],c[1]+oc[1],"100 * cash PP&E / operating cash flow")
        for metric in ("capex","ocf","revenue","operating_income","net_income","fcf_proxy","finance_lease_principal"):
            entries=[calc.get((co,y,metric)) for co in ISSUERS]
            if any(x is None for x in entries):continue
            result("FOUR",y,metric,sum(x[0] for x in entries),sum((x[1] for x in entries),[]),"sum four calendarized global consolidated amounts",
                   "2019–20 Meta net PP&E means combined historical CapEx/FCF basis is approximate." if y<2021 and metric in ("capex","fcf_proxy") else "Not US domestic spend or AI-only spend.")
        for metric,num,den in [("capex_revenue_pct","capex","revenue"),("capex_ocf_pct","capex","ocf"),("operating_margin_pct","operating_income","revenue")]:
            n,d=[calc["FOUR",y,m] for m in (num,den)]
            result("FOUR",y,metric,100*n[0]/d[0],n[1]+d[1],f"100 * combined {num} / combined {den}")
    write(out/"issuer_calendar_ytd.csv",list(calendar_rows[0]),calendar_rows)
    headcount=[]
    for co in ISSUERS:
        for y in range(2019,2027):
            p=f"{y}-{'06-30' if co=='MSFT' else '09-30'}"
            oid=corp_ix[co,"headcount",p,p]
            us=corp_ix.get((co,"headcount_us",p,p))
            headcount.append(dict(issuer=co,period_end=p,global_headcount=observations[oid]["value"],global_observation_id=oid,
                us_headcount=observations[us]["value"] if us else "",us_observation_id=us or "",
                note="MSFT full-time, June fiscal year end; approximate" if co=="MSFT" else "September end, worldwide; Amazon full- and part-time excluding contractors/temporary workers"))
    write(out/"issuer_headcount.csv",list(headcount[0]),headcount)


    claims=[];transforms=[]
    def claim(cid,txt,parents,scope,uncertainty,method=None,params=None):
        parents=list(dict.fromkeys(parents));src=sorted({observations[oid]["source_id"] for oid in parents});tid=""
        if method:
            tid="ch07_"+cid
            transforms.append(dict(transform_id=tid,method=method,version="1",code_ref="research/v2026.12/CH-07/build.py",
                parent_observation_ids=";".join(parents),parameters_json=json.dumps(params or {},sort_keys=True),notes="Exact inputs; no interpolation."))
        claims.append(dict(claim_id="CH07_"+cid,release_id=RELEASE,task_id=TASK,claim_text=txt,evidence_type="derived" if method else "observed",
            observation_ids=";".join(parents),source_ids=";".join(src),transform_id=tid,scope=scope,uncertainty=uncertainty,
            review_status="pending",review_note="Author source and computation checks; independent maintainer review pending."))
    def pairs(sids,periods):return [obs(s,p) for s in sids for p in periods]
    Q25="2025-07-01";Q22="2022-07-01";Q19="2019-07-01"
    claim("investment",f"Real US private nonresidential investment reached ${v('PNFIC1',Q3)/1000:.2f}T SAAR in 2026 Q3, up {change('PNFIC1',Q3,Q25):.1f}% YoY and {change('PNFIC1',Q3,Q19):.1f}% since 2019 Q3; residential investment changed {change('PRFIC1',Q3,Q25):+.1f}% YoY.",
          pairs(["PNFIC1","PRFIC1"],[Q19,Q25,Q3]),"US domestic fixed investment","Chained 2017 dollars, annual rates; estimates subject to revision.","matched-quarter percent changes")
    components=["B009RX1Q020SBEA","Y033RX1Q020SBEA","Y001RX1Q020SBEA","A679RX1Q020SBEA"]
    claim("composition",f"Real nonresidential structures, equipment, IP products and information processing equipment/software changed {', '.join(f'{change(s,Q3,Q25):+.1f}%' for s in components)} YoY respectively in 2026 Q3.",
          pairs(components,[Q25,Q3]),"US domestic private fixed investment","Information processing equipment/software overlaps other categories; no summation of chained dollars.","matched-quarter percent changes")
    claim("production",f"November 2026 total industrial production was {v('INDPRO',NOV):.1f} (2022=100), {change('INDPRO',NOV,'2025-11-01'):+.1f}% YoY; total capacity utilization {v('TCU',NOV):.1f}%, manufacturing utilization {v('MCUMFN',NOV):.1f}%.",
          pairs(["INDPRO"],["2025-11-01",NOV])+pairs(["TCU","MCUMFN"],[NOV]),"US Fed G.17","Utilization is estimated; preliminary latest readings; indexes measure physical output.","matched-month percent change")
    claim("construction",f"Private data-center construction in October 2026 was ${v('private_data_center',OCT)/1000:.1f}B SAAR, {change('private_data_center',OCT,'2025-10-01'):+.1f}% YoY; general private office {change('private_general_office',OCT,'2025-10-01'):+.1f}% and private manufacturing {change('PRMFGCONS',OCT,'2025-10-01'):+.1f}%.",
          pairs(["private_data_center","private_general_office","PRMFGCONS"],["2025-10-01",OCT]),"US private construction, nominal SAAR","Data centers nested in private office; structures not IT equipment; recent preliminary.","matched-month percent changes")
    claim("applications",f"November 2026 had {v('BABATOTALSAUS',NOV):,.0f} US business applications and {v('BAHBATOTALSAUS',NOV):,.0f} high-propensity applications; the latter are {100*v('BAHBATOTALSAUS',NOV)/v('BABATOTALSAUS',NOV):.1f}% of total.",
          pairs(["BABATOTALSAUS","BAHBATOTALSAUS"],[NOV]),"US Census BFS, seasonally adjusted","Applications are not actual payroll-employing starts.","high-propensity / total * 100")
    claim("births",f"BLS recorded {v('bed_births_thousands','2026-01-01')*1000:,.0f} private establishment births in 2026 Q1; latest comparable births/deaths quarter 2025 Q2 had {v('bed_births_thousands','2025-04-01')*1000:,.0f} births and {v('bed_deaths_thousands','2025-04-01')*1000:,.0f} deaths.",
          pairs(["bed_births_thousands"],["2026-01-01","2025-04-01"])+pairs(["bed_deaths_thousands"],["2025-04-01"]),"US private-sector BED","Deaths unavailable latest three quarters; not firm counts.")
    def cv(co,y,m):return calc[co,y,m][0]
    def cp(co,y,m):return calc[co,y,m][1]
    claim("cash_capex",f"Four companies spent ${cv('FOUR',2026,'capex')/1000:.3f}B on global gross cash PP&E in January–September 2026, {pct(cv('FOUR',2026,'capex'),cv('FOUR',2025,'capex')):+.1f}% versus the same 2025 period (${cv('FOUR',2025,'capex')/1000:.3f}B).",
          cp("FOUR",2026,"capex")+cp("FOUR",2025,"capex"),"AMZN, Alphabet, Meta, Microsoft global consolidated","Gross cash purchases exclude noncash lease additions, principal and proceeds; not all AI; not US-only.",
          "sum matched Jan-Sep issuer cash purchases; Microsoft FY - H1 + Sep quarter",{"years":[2025,2026]})
    claim("cash_coverage",f"Combined operating cash flow was ${cv('FOUR',2026,'ocf')/1000:.1f}B; cash PP&E absorbed {cv('FOUR',2026,'capex_ocf_pct'):.1f}% of it versus {cv('FOUR',2025,'capex_ocf_pct'):.1f}% in Jan–Sep 2025. FCF proxy changed to ${cv('FOUR',2026,'fcf_proxy')/1000:.1f}B from ${cv('FOUR',2025,'fcf_proxy')/1000:.1f}B.",
          cp("FOUR",2026,"fcf_proxy")+cp("FOUR",2025,"fcf_proxy"),"Four global consolidated companies","FCF proxy = operating cash flow less cash PP&E; not official issuer FCF; no finance lease principal subtraction.",
          "sum OCF and cash PP&E; OCF minus CapEx; cash PP&E / OCF")
    claim("profit",f"Combined Jan–Sep revenue grew {pct(cv('FOUR',2026,'revenue'),cv('FOUR',2025,'revenue')):.1f}% YoY and operating income grew {pct(cv('FOUR',2026,'operating_income'),cv('FOUR',2025,'operating_income')):.1f}%; Meta operating income changed {pct(cv('META',2026,'operating_income'),cv('META',2025,'operating_income')):+.1f}%.",
          cp("FOUR",2026,"revenue")+cp("FOUR",2025,"revenue")+cp("FOUR",2026,"operating_income")+cp("FOUR",2025,"operating_income"),
          "Global consolidated financial statements","Net income includes non-operating items; operating income is preferred for margin comparison.","matched-calendar percent growth")
    lease_parents=cp("FOUR",2026,"finance_lease_principal")+cp("MSFT",2026,"finance_lease_assets")
    claim("lease",f"Four issuers disclosed ${cv('FOUR',2026,'finance_lease_principal')/1000:.1f}B in financing cash flows/principal on finance leases in Jan–Sep 2026. Microsoft separately obtained ${cv('MSFT',2026,'finance_lease_assets')/1000:.1f}B of finance-lease ROU assets; neither amount is included in gross cash purchases.",
          lease_parents,"Global consolidated, calendar Jan–Sep","Financing payments settle existing liabilities; noncash asset additions differ from cash purchase and liability stocks; no aggregate lease-adjusted CapEx inferred.",
          "sum financing flows and calendarize MSFT lease additions")
    parents=[]
    for co in ISSUERS:
        mo="06-30" if co=="MSFT" else "09-30"
        parents.extend(corp_ix[co,"headcount",f"{y}-{mo}",f"{y}-{mo}"] for y in (2025,2026))
    shifts=[pct(float(observations[parents[k+1]]["value"]),float(observations[parents[k]]["value"])) for k in range(0,len(parents),2)]
    claim("headcount",f"Global headcount YoY: Amazon {shifts[0]:+.1f}%, Alphabet {shifts[1]:+.1f}%, Meta {shifts[2]:+.1f}%, Microsoft {shifts[3]:+.1f}%.",
          parents,"September dates for Amazon/Alphabet/Meta; June fiscal year-end for MSFT","Global total headcount, differences in worker definition/date; no net US tech jobs or causal inference.","matched-date percent changes")
    claim("labor",f"November 2026 US Information payroll jobs changed {change('USINFO',NOV,'2025-11-01'):+.1f}% YoY versus total nonfarm {change('PAYEMS',NOV,'2025-11-01'):+.1f}%; computer systems design {change('CES6054150001',NOV,'2025-11-01'):+.1f}%.",
          pairs(["USINFO","PAYEMS","CES6054150001"],["2025-11-01",NOV]),"US establishment jobs, reused CH-03","Information not all tech employment, computer systems design lies in professional services, neither includes all hyperscaler workers.","matched-month percent changes")

    for name,records in [("series.csv",definitions.values()),("sources.csv",sources.values()),("observations.csv",observations.values()),("claims.csv",claims),("transforms.csv",transforms)]:
        write(bundle/name,vintage.SCHEMAS[name],records)
    (bundle/"preflight.json").write_text(json.dumps(dict(schema_version=1,release_id=RELEASE,chapter=TASK,mode="real",
        approval_status="approved",approval_ref="https://github.com/crazysal/us-economic-observatory/issues/12",series=list(resolved.values())),indent=2)+"\n",encoding="utf-8")
    draw_charts(out,macro_ix,calc,observations,corp_ix)
    vintage.validate_bundle(bundle);snapshot=vintage.freeze(bundle,out/"snapshots");vintage.verify(snapshot)
    print(f"{len(definitions)} definitions; {len(observations)} observations/status; {len(claims)} claims; {len(shared)} reused series")
    print(f"Validated, frozen and verified: {snapshot}")
    for c in claims:print(c["claim_text"])

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
