"""Integrate frozen chapter evidence, without network or overwriting source packs."""
from __future__ import annotations

import argparse
import calendar
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools import vintage
from tools.replay_release import replay, identical
from charts import draw_charts

RELEASE = "v2026.12"
CHAPTERS = [f"CH-{i:02d}" for i in range(1, 13)]
YEARS = list(range(2019, 2027))
MEASURED = {"observed", "preliminary", "derived"}
# Semantic identity: do not treat selector synonyms, geography aliases or
# numerically similar measures as interchangeable. Preserve ancillary rules.
SEMANTIC = ("series_id", "definition_version", "publisher", "series_code", "concept",
            "frequency", "unit", "scale", "seasonal_adjustment", "price_basis",
            "geography_scope", "period_type")


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(items):
    return hashlib.sha256(json.dumps(items, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()[:20]


def series_key(r):
    return r["series_id"] + "." + r["definition_version"] + "." + fingerprint([r[k] for k in SEMANTIC])


def qualified(r, key):
    return r["chapter"] + ":" + r[key]


def observed_value(r):
    return Decimal(r["value"]) if r["value"] else None


def reconcile(rows):
    """Only collapse a common value/status; *all* origins stay in lineage."""
    values = {observed_value(r) for r in rows}
    statuses = {r["status"] for r in rows}
    vintages = {r["vintage"] for r in rows}
    release_dates = {r["release_date"] for r in rows}
    if len(values) != 1 or len(statuses) != 1:
        return "", "conflict", "value_or_status_conflict"
    v = next(iter(values))
    status = next(iter(statuses))
    state = "single_origin" if len(rows) == 1 else (
        "equal_value_distinct_vintage_labels" if len(vintages) > 1 or len(release_dates) > 1 else "equal_value_same_vintage_labels")
    return "" if v is None else format(v, "f"), status, state


def canonicalize(defs, observations, sources, out):
    dkey = {(r["chapter"], r["series_id"], r["definition_version"]): series_key(r) for r in defs}
    if len(dkey) != len(defs):
        raise ValueError("Duplicate qualified series definition")
    definitions = defaultdict(list)
    for r in defs:
        definitions[series_key(r)].append(r)
    source_map = {(r["chapter"], r["source_id"]): r for r in sources}
    if len(source_map) != len(sources):
        raise ValueError("Duplicate qualified source")
    groups = defaultdict(list)
    for r in observations:
        key = (dkey[r["chapter"], r["series_id"], r["definition_version"]],
               r["geography_id"], r["period_start"], r["period_end"])
        groups[key].append(r)
    master, lineage, lookup = [], [], {}
    per_series = defaultdict(Counter)
    for key, rs in sorted(groups.items()):
        sid, geo, start, end = key
        # Check against definitions even if labels coincide.
        definition = definitions[sid][0]
        for r in rs:
            if any(r[k] != definition[k] for k in ("unit", "scale", "period_type", "seasonal_adjustment", "price_basis")):
                raise ValueError(f"Observation definition mismatch: {key}")
        oid = sid + "." + fingerprint([geo, start, end])
        val, status, agreement = reconcile(rs)
        rights = {source_map[r["chapter"], r["source_id"]]["redistribution_status"] for r in rs}
        right = "permitted_only" if rights == {"permitted"} else "reference_only_present" if "reference_only" in rights else "other_review"
        master.append(dict(release_id=RELEASE, canonical_id=oid, canonical_series_id=sid,
                           geography_id=geo, geography_scope=definition["geography_scope"], period_start=start,
                           period_end=end, value=val, unit=definition["unit"], scale=definition["scale"],
                           status=status, agreement=agreement, origin_count=len(rs), rights=right))
        count = per_series[sid]
        count["groups"] += 1
        if len(rs) > 1:
            count["overlap_groups"] += 1
            count[agreement] += 1
            count["vintage_label_disagreements"] += len({r["vintage"] for r in rs}) > 1
        for r in sorted(rs, key=lambda x: qualified(x, "observation_id")):
            src = source_map[r["chapter"], r["source_id"]]
            qid = qualified(r, "observation_id")
            if qid in lookup:
                raise ValueError(f"Duplicate qualified observation: {qid}")
            lookup[qid] = oid, agreement
            lineage.append(dict(release_id=RELEASE, canonical_id=oid, chapter=r["chapter"],
                                observation_id=r["observation_id"], source_id=r["source_id"],
                                value=r["value"], status=r["status"], release_date=r["release_date"],
                                vintage=r["vintage"], rights=src["redistribution_status"]))
    if len(lineage) != len(observations):
        raise ValueError("Lineage lost an observation")
    series_rows, series_map, overlaps = [], [], []
    by_alias = defaultdict(list)
    for sid, rs in sorted(definitions.items()):
        r = rs[0]
        chapters = ";".join(sorted(x["chapter"] for x in rs))
        differ = ";".join(k for k in ("aggregation_rule", "revision_policy", "break_note", "comparable_to")
                          if len({x[k] for x in rs}) > 1)
        series_rows.append(dict(release_id=RELEASE,canonical_series_id=sid, **{k:r[k] for k in SEMANTIC},
                                chapters=chapters, ancillary_metadata_differences=differ))
        by_alias[r["series_id"]].append(sid)
        for x in rs:
            series_map.append(dict(release_id=RELEASE,chapter=x["chapter"], series_id=x["series_id"],
                                   definition_version=x["definition_version"], canonical_series_id=sid))
        if len(rs) > 1:
            c = per_series[sid]
            overlaps.append(dict(series_id=r["series_id"], canonical_series_id=sid, chapters=chapters,
                                 groups=c["groups"], repeated_groups=c["overlap_groups"],
                                 equal_same_vintage_labels=c["equal_value_same_vintage_labels"],
                                 equal_distinct_vintage_labels=c["equal_value_distinct_vintage_labels"],
                                 vintage_label_disagreements=c["vintage_label_disagreements"],
                                 conflicting_groups=c["value_or_status_conflict"],
                                 ancillary_metadata_differences=differ))
    conflicts = [dict(series_id=k, canonical_series_ids=";".join(v), treatment="kept distinct; no semantic bridge")
                 for k,v in sorted(by_alias.items()) if len(v)>1]
    for name, rs, columns in [("master_series.csv",series_rows,list(series_rows[0])),
                              ("series_map.csv",series_map,list(series_map[0])),
                              ("master_observations.csv",master,list(master[0])),
                              ("observation_lineage.csv",lineage,list(lineage[0])),
                              ("overlap_review.csv",overlaps,list(overlaps[0]) if overlaps else
                               ["series_id","canonical_series_id","chapters","groups","repeated_groups","equal_same_vintage_labels","equal_distinct_vintage_labels","vintage_label_disagreements","conflicting_groups","ancillary_metadata_differences"]),
                              ("definition_conflicts.csv",conflicts,["series_id","canonical_series_ids","treatment"])]:
        write(out/name, columns, rs)
    return lookup, dict(input_definitions=len(defs), canonical_definitions=len(definitions),
                        input_observations=len(observations), canonical_observations=len(master),
                        lineage_rows=len(lineage), repeated_groups=sum(x["repeated_groups"] for x in overlaps),
                        equal_distinct_vintage_labels=sum(x["equal_distinct_vintage_labels"] for x in overlaps),
                        vintage_label_disagreements=sum(x["vintage_label_disagreements"] for x in overlaps),
                        conflict_groups=sum(r["status"]=="conflict" for r in master),
                        semantic_alias_conflicts=len(conflicts), statuses=dict(Counter(r["status"] for r in master)),
                        rights=dict(Counter(r["rights"] for r in master)))


def dates(year, basis):
    if basis in ("NOV","OCT","SEP"):
        m = {"NOV":11,"OCT":10,"SEP":9}[basis]
        return f"{year}-{m:02d}-01", f"{year}-{m:02d}-{calendar.monthrange(year,m)[1]}"
    if basis in ("Q3", "Q3-END-MONTH"): return f"{year}-07-01", f"{year}-09-30"
    if basis in ("AY","JUN-YEAR"): return f"{year-1}-07-01", f"{year}-06-30"
    if basis == "FY": return f"{year-1}-10-01", f"{year}-09-30"
    if basis == "FY-END": return f"{year}-09-30", f"{year}-09-30"
    if basis == "CY": return f"{year}-01-01", f"{year}-12-31"
    if basis in ("JAN-SEP","JAN-OCT","JAN-NOV"):
        return f"{year}-01-01", f"{year}-"+{"JAN-SEP":"09-30","JAN-OCT":"10-31","JAN-NOV":"11-30"}[basis]
    if basis == "NOV-END": return f"{year}-11-30", f"{year}-11-30"
    if basis == "2026-FALL": return f"{year}-11-16", f"{year}-11-16"
    if basis == "NOV-WEEK": return f"{year}-11-01", f"{year}-11-30"
    raise ValueError(f"Unknown window {basis}")


def measured(parents):
    return bool(parents) and all(r is not None and r["status"] in MEASURED and r["value"] != "" for r in parents)


def arithmetic(op, vals, divisor):
    """Every operation is declared by the selected metric, no inferred aggregation."""
    a = vals[0]
    if op == "level": z = a
    elif op == "difference": z = a - vals[1]
    elif op in ("sum","monthly_sum"): z = sum(vals)
    elif op == "ratio": z = 100*a/vals[1]
    elif op == "raw_ratio": z = a/vals[1]
    elif op == "stock_pop": z = 1000*a/vals[1]
    elif op == "greenfield": z = 100*(a+vals[1])/vals[2]
    elif op == "stock_gdp": z = 100*a/(1000*vals[1])
    elif op == "flow_gdp": z = 100*a/(1000*vals[1]/4)
    elif op == "fiscal_deficit_ratio": z = 100*(a-vals[1])/(1000*sum(vals[2:])/4)
    elif op == "fiscal_debt_ratio": z = 100*a/(1000*sum(vals[1:])/4)
    elif op == "mortgage":
        rate = a/1200
        z = Decimal(320000)/360 if rate == 0 else Decimal(320000)*rate/(1-(1+rate)**-360)
    elif op == "monthly_ratio":
        n = len(vals)//2
        z = 100*sum(vals[:n])/sum(vals[n:])
    else: raise ValueError(op)
    return z/divisor


def build_metrics(specs, obs, lookup, defs, sources, replay_path, out):
    ix = {(r["chapter"],r["series_id"],r["geography_id"],r["period_start"],r["period_end"]):r for r in obs}
    oq = {qualified(r,"observation_id"):r for r in obs}
    d = {(r["chapter"],r["series_id"]):r for r in defs}
    sr={(r["chapter"],r["source_id"]):r for r in sources}
    issuer = {(int(r["year"]),r["metric"]):r for r in read(replay_path/"CH-07"/"issuer_calendar_ytd.csv") if r["issuer"]=="FOUR"}
    identical(replay_path/"CH-07"/"issuer_calendar_ytd.csv", ROOT/"data/processed"/RELEASE/"CH-07/issuer_calendar_ytd.csv")
    output = []
    for s in specs:
        op, basis, inputs = s["operation"], s["basis"], s["inputs"].split(";")
        if op != "issuer_table":
            selectors = [tuple(x.split(":")) for x in inputs]
            for c, code, geo in selectors:
                if (c,code) not in d or not any(k[:3]==(c,code,geo) for k in ix):
                    raise ValueError(f"Unresolved input: {s['metric_id']} {c}:{code}:{geo}")
                if op in ("monthly_sum","monthly_ratio") and (d[c,code]["frequency"]!="monthly" or d[c,code]["period_type"]!="flow"):
                    raise ValueError("Cannot sum non-monthly-flow input")
        for year in YEARS:
            start, end = dates(year,basis)
            parents, value, note = [], None, ""
            if op == "issuer_table":
                r = issuer.get((year,inputs[0]))
                if r:
                    if (r["period_start"],r["period_end"]) != (start,end):
                        raise ValueError("Issuer window mismatch")
                    parents = [oq["CH-07:"+p] for p in r["observation_ids"].split(";")]
                    if measured(parents) and r["value"] != "":
                        value = Decimal(r["value"])/Decimal(s["divisor"])
                    note = "Accepted calendarized issuer table; "+r["formula"]
            elif basis=="NOV-WEEK":
                rs = [r for k,r in ix.items() if k[:3]==selectors[0] and start<=k[4]<=end]
                # Latest *selected* weekly anchor in the already frozen chapter;
                # not necessarily every weekly print. Preserve actual dates.
                if rs:
                    r=max(rs,key=lambda x:x["period_end"]);parents=[r]
                    start,end=r["period_start"],r["period_end"]
            elif op in ("monthly_sum","monthly_ratio"):
                for k in selectors:
                    for m in range(1,int(end[5:7])+1):
                        parents.append(ix.get((*k,f"{year}-{m:02d}-01",f"{year}-{m:02d}-{calendar.monthrange(year,m)[1]}")))
            elif op in ("fiscal_deficit_ratio","fiscal_debt_ratio"):
                parents = [ix.get((*k,start,end)) for k in selectors[:-1]]
                k=selectors[-1]
                for y,m,e in [(year-1,10,12),(year,1,3),(year,4,6),(year,7,9)]:
                    parents.append(ix.get((*k,f"{y}-{m:02d}-01",f"{y}-{e:02d}-{calendar.monthrange(y,e)[1]}")))
            elif op=="stock_pop":
                parents=[ix.get((*selectors[0],start,end)),ix.get((*selectors[1],f"{year}-09-01",f"{year}-09-30"))]
            else:
                parents=[ix.get((*k,start,end)) for k in selectors]
            if op != "issuer_table" and measured(parents):
                if any(lookup[qualified(r,"observation_id")][1]=="value_or_status_conflict" for r in parents):
                    raise ValueError(f"Metric input in unresolved overlap: {s['metric_id']}")
                value=arithmetic(op,[Decimal(r["value"]) for r in parents],Decimal(s["divisor"]))
            actual=[r for r in parents if r is not None]
            statuses=sorted({r["status"] for r in actual})
            if value is None:
                status="unavailable"
                note=("Publisher scenario excluded from measured panel" if "scenario" in statuses else
                      "No complete comparable window in accepted chapter evidence")
            else:
                status="preliminary" if "preliminary" in statuses else (
                    actual[0]["status"] if op=="level" else "derived")
            refs=list(dict.fromkeys(qualified(r,"observation_id") for r in actual))
            rights=sorted({sr[r["chapter"],r["source_id"]]["redistribution_status"] for r in actual})
            output.append(dict(release_id=RELEASE,metric_id=s["metric_id"],year=year,domain=s["domain"],
                               period_basis=basis,period_start=start,period_end=end,value="" if value is None else f"{value:.8f}",
                               unit=s["unit"],status=status,parent_status=";".join(statuses),
                               operation=op,source_rights=";".join(rights),source_refs=";".join(sorted({qualified(r,"source_id") for r in actual})),
                               observation_refs=";".join(refs),canonical_refs=";".join(dict.fromkeys(lookup[q][0] for q in refs)),
                               note=note))
    by={(r["metric_id"],r["year"]):r for r in output}
    specmap={s["metric_id"]:s for s in specs}
    for r in output:
        mode=specmap[r["metric_id"]]["change_mode"]
        r["change_mode"]=mode
        for label, base in [("yoy",r["year"]-1),("from_2019",2019),("from_2022",2022)]:
            q=by.get((r["metric_id"],base))
            r[label]=""
            if q is not None and r["value"] and q["value"] and base<=r["year"]:
                a,b=Decimal(r["value"]),Decimal(q["value"])
                if mode=="pct" and b!=0:r[label]=f"{100*(a/b-1):.6f}"
                elif mode in ("pp","delta"):r[label]=f"{a-b:.6f}"
                else:continue
            r[label+"_anchor"] = f"{r['metric_id']}:{base}" if r[label] else ""
    write(out/"metric_history.csv",list(output[0]),output)
    return output


def main(release, out, existing=None):
    if release != RELEASE: raise ValueError("Inaugural metric catalog requires explicit review for a new vintage")
    out.mkdir(parents=True,exist_ok=False)
    replay_path=existing or out/"replay"
    if existing is None: replay(release,replay_path,export=True)
    inventory=json.loads((replay_path/"inventory.json").read_text())
    if inventory["release_id"] != release or [c["chapter"] for c in inventory["chapters"]]!=CHAPTERS:
        raise ValueError("Expected all twelve verified chapter packs")
    tables=defaultdict(list)
    manifests={}
    for ch in CHAPTERS:
        path=replay_path/ch/"snapshots/staged"/release/ch
        vintage.verify(path)
        accepted=ROOT/"research"/release/ch/"bundle_manifest.json"
        identical(path/"manifest.json",accepted)
        manifests[ch]=digest(accepted)
        for name in ("series","observations","sources","claims","transforms"):
            tables[name].extend(dict(release_id=release,chapter=ch,**{k:v for k,v in r.items() if k!="release_id"}) for r in read(path/(name+".csv")))
    for kind in ("sources","claims","transforms"):
        rows=tables[kind]
        write(out/(kind+"_qualified.csv"),list(rows[0]),rows)
    # Selected explicit geography equivalences are validated against the raw
    # chapter universe, but never used to merge distinct source concepts.
    triplets={(r["chapter"],r["series_id"],r["geography_id"]) for r in tables["observations"]}
    for r in read(HERE/"geography_map.csv"):
        if (r["chapter"],r["series_id"],r["source_geography_id"]) not in triplets:
            raise ValueError("Unknown geography crosswalk entry")
    lookup, info=canonicalize(tables["series"],tables["observations"],tables["sources"],out)
    specs=read(HERE/"metrics.csv")
    if len({s["metric_id"] for s in specs})!=len(specs):raise ValueError("Duplicate selected metric ID")
    result=build_metrics(specs,tables["observations"],lookup,tables["series"],tables["sources"],replay_path,out)
    claims={qualified(r,"claim_id"):r for r in tables["claims"]}
    tests=read(HERE/"hypotheses.csv")
    for t in tests:
        for name in ("support_claims","counter_claims"):
            for q in t[name].split(";"):
                if q not in claims:raise ValueError("Unknown hypothesis claim: "+q)
        for m in t["metrics"].split(";"):
            if m not in {s["metric_id"] for s in specs}:raise ValueError("Unknown hypothesis metric: "+m)
    # A small catalog of actual issuer/publisher facts, transformed values and their
    # provenance supports the report. Full master and origin tables stay local.
    relationships=build_relationships(result,out)
    balance=build_balance_sheet(result,out)
    scorecard(out/"scorecard.md",specs,result)
    draw_charts(out,specs,result)
    info.update(release_id=release,cutoff=json.loads((ROOT/"config/runs"/(release+".json")).read_text())["cutoff"],
                input_sources=len(tables["sources"]),input_claims=len(tables["claims"]),input_transforms=len(tables["transforms"]),
                input_figures=sum(len(c["figures"]) for c in inventory["chapters"]),
                metric_definitions=len(specs),metric_rows=len(result),metric_status=dict(Counter(r["status"] for r in result)),
                hypothesis_tests=len(tests),relationship_rows=len(relationships),balance_sheet_rows=len(balance),chapter_manifests=manifests,
                mode="inaugural as-published chapter evidence; no prior release for revision decomposition",
                input_hashes={p.name:digest(p) for p in [HERE/"build.py",HERE/"charts.py",HERE/"metrics.csv",HERE/"hypotheses.csv",HERE/"relationships.csv",HERE/"geography_map.csv",HERE/"balance_sheet_catalog.csv",ROOT/"config/runs"/(release+".json")]},
                artifacts={p.name:digest(p) for p in sorted(out.iterdir()) if p.is_file()})
    (out/"integration_manifest.json").write_text(json.dumps(info,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in info.items() if k not in ("artifacts","chapter_manifests")},indent=2))


def build_relationships(history,out):
    by={(r["metric_id"],r["year"]):r for r in history}
    rows=[]
    for spec in read(HERE/"relationships.csv"):
        parents=[]
        vals=[]
        for ref in (spec["left"],spec["right"]):
            mid,yr,field=ref.split(":")
            r=by[mid,int(yr)]
            if not r[field]:raise ValueError("Unavailable comparison input: "+ref)
            vals.append(Decimal(r[field]))
            parents.append(r)
            if field in ("yoy","from_2019","from_2022"):
                anchor=r[field+"_anchor"]
                mid2,y2=anchor.split(":");parents.append(by[mid2,int(y2)])
        a,b=vals
        op=spec["operation"]
        if op=="difference":v=a-b
        elif op=="divide":v=a/b
        elif op=="relative_change":v=a/b-1
        else:raise ValueError(op)
        v*=Decimal(spec["multiplier"])
        rows.append(dict(**spec,value=f"{v:.6f}",status="preliminary" if any(r["status"]=="preliminary" for r in parents) else "derived",
                         metric_refs=";".join(dict.fromkeys(f"{r['metric_id']}:{r['year']}" for r in parents)),
                         observation_refs=";".join(dict.fromkeys(q for r in parents for q in r["observation_refs"].split(";") if q)),
                         source_refs=";".join(sorted({q for r in parents for q in r["source_refs"].split(";") if q}))))
    write(out/"cross_relationships.csv",list(rows[0]),rows)
    return rows


def build_balance_sheet(history,out):
    by={(r["metric_id"],r["year"]):r for r in history}
    rows=[]
    for r in read(HERE/"balance_sheet_catalog.csv"):
        x=by[r["metric_id"],2026]
        if not x["value"]:raise ValueError("Missing balance sheet anchor")
        rows.append(dict(**r,period_start=x["period_start"],period_end=x["period_end"],value=x["value"],unit=x["unit"],
                         status=x["status"],metric_ref=x["metric_id"]+":2026",observation_refs=x["observation_refs"],
                         source_refs=x["source_refs"]))
    write(out/"balance_sheet.csv",list(rows[0]),rows)
    return rows


def scorecard(path,specs,history):
    by={(r["metric_id"],r["year"]):r for r in history}
    lines=["# Integrated rolling trajectory — v2026.12","",
           "Cutoff December 26, 2026 Pacific. Fixed within-year windows; units and periods differ across rows. "
           "AY = academic year ending June; JUN-YEAR = Census year ending June; FY = federal fiscal year ending September "
           "(SPY September fiscal year is issuer-defined); CY = calendar year; Q3 = quarter ending September. "
           "NOV-WEEK = last selected November PMMS week. Q3-END-MONTH = September population denominator. "
           "2026-FALL = Nov 16 responding-institution survey (no historical comparable panel); NOV-END = Nov 30 processing snapshot. Jan–Sep/Oct/Nov are matched YTD flows. Blank dash = unavailable or forecast excluded, not zero. "
           "Asterisk = preliminary input. Annual 2026 figures not yet available are blank. "
           "The CSV includes qualified observation/source IDs, canonical IDs, statuses and calculation modes.",""]
    for domain in dict.fromkeys(s["domain"] for s in specs):
        lines.extend([f"## {domain}","",
                      "| Metric (unit; window) | 2019 | 2022 | 2023 | 2024 | 2025 | 2026 |",
                      "|---|---:|---:|---:|---:|---:|---:|"])
        for s in [s for s in specs if s["domain"]==domain]:
            cells=[]
            for y in (2019,2022,2023,2024,2025,2026):
                r=by[s["metric_id"],y]
                val=float(r["value"]) if r["value"] else None
                cells.append("—" if val is None else f"{val:,.2f}"+("*" if r["status"]=="preliminary" else ""))
            lines.append("| "+s["label"]+" ("+s["unit"]+"; "+s["basis"]+") | "+" | ".join(cells)+" |")
        lines.append("")
    path.write_text("\n".join(lines).rstrip()+"\n",encoding="utf-8")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--replay",type=Path,help="Existing verified replay directory; each snapshot reverified")
    a=p.parse_args()
    main(RELEASE,a.out.resolve(),a.replay.resolve() if a.replay else None)
