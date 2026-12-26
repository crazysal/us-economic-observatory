"""Build CH-01's review tables, claim lineage and FND-02 bundle from the frozen panel."""
from __future__ import annotations

import argparse
import calendar
import csv
import json
import math
from datetime import date
from html import escape
from pathlib import Path
from shutil import copyfile
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools.vintage import SCHEMAS, freeze, validate_bundle, verify

DATA = ROOT / "data/processed/v2026.12/CH-01"
RELEASE = "v2026.12"
LATEST = "2026-07-01"


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write(path, fields, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def quarter(period):
    d = date.fromisoformat(period)
    return f"{d.year}Q{(d.month - 1)//3 + 1}"


def end(period):
    d = date.fromisoformat(period)
    month = d.month + 2
    return str(date(d.year, month, calendar.monthrange(d.year, month)[1]))


def lag(period, n):
    d = date.fromisoformat(period)
    q = d.year * 4 + (d.month - 1)//3 - n
    return f"{q//4:04d}-{(q%4)*3+1:02d}-01"


def pct(a, b, power=1):
    return (100*((a/b)**power - 1) if a is not None and b is not None and a > 0 and b > 0 else None)


def fmt(x):
    return "" if x is None else f"{x:.2f}"


def oid(sid, period):
    return f"{sid}.{quarter(period)}"


def line_chart(path, panel, periods, groups):
    """Simple, self-contained vector plot. Lines are actual quarters; labels use 2019Q3 = 100."""
    baseline = "2019-07-01"
    dates = [p for p in periods if p >= baseline]
    colors = ["#006d77", "#315a9c", "#b55b00", "#74639a", "#64748b"]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="650" viewBox="0 0 900 650">',
           '<rect width="900" height="650" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#172b3a">',
           '<text x="25" y="34" font-size="22" font-weight="bold">Output, work and compensation</text>',
           '<text x="25" y="56" font-size="13">Quarterly levels, 2019Q3 = 100 • December 2026 vintage</text>']
    for ix, (title, items) in enumerate(groups):
        top = 95 + ix*270
        x0, x1 = 65, 710
        height = 195
        all_values = [[100 * panel[s][p] / panel[s][baseline] for p in dates] for s, _ in items]
        low = math.floor(min(min(x) for x in all_values)/5)*5
        high = math.ceil(max(max(x) for x in all_values)/5)*5
        def xx(i):
            return x0 + i*(x1-x0)/(len(dates)-1)
        def yy(v):
            return top + height*(high-v)/(high-low)
        svg.append(f'<text x="25" y="{top-12}" font-size="15" font-weight="bold">{escape(title)}</text>')
        for y in range(low, high+1, 5):
            svg.extend([f'<line x1="{x0}" x2="{x1}" y1="{yy(y):.1f}" y2="{yy(y):.1f}" stroke="#d9e1e5" stroke-width="1"/>',
                        f'<text x="{x0-7}" y="{yy(y)+4:.1f}" font-size="11" text-anchor="end">{y}</text>'])
        for j, p in enumerate(dates):
            if p[5:] == "07-01":
                svg.append(f'<text x="{xx(j):.1f}" y="{top+height+18}" font-size="11" text-anchor="middle">{p[:4]}</text>')
        for i, ((_, label), values) in enumerate(zip(items, all_values)):
            points = " ".join(f"{xx(j):.1f},{yy(v):.1f}" for j,v in enumerate(values))
            c=colors[i]
            svg.append(f'<polyline points="{points}" fill="none" stroke="{c}" stroke-width="2.5" stroke-linejoin="round"/>')
            svg.append(f'<line x1="730" x2="747" y1="{top+22+i*27}" y2="{top+22+i*27}" stroke="{c}" stroke-width="3"/>')
            svg.append(f'<text x="754" y="{top+26+i*27}" font-size="11">{escape(label)} {values[-1]:.1f}</text>')
    svg.append('<text x="25" y="635" font-size="11">Source: BEA and BLS via FRED, December 23 and December 8, 2026. Sector universes differ.</text></g></svg>')
    path.write_text("\n".join(svg)+"\n")


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    bundle = out / "bundle"
    bundle.mkdir()
    for name in ("series.csv", "sources.csv", "preflight.json"):
        copyfile(HERE / name, bundle / name)
    run = ROOT / "config/runs/v2026.12.json"
    copyfile(run, bundle / "run.json")
    definitions = {r["series_id"]:r for r in read(HERE/"series.csv")}
    sources = {r["source_id"].removeprefix("src_"):r for r in read(HERE/"sources.csv")}
    rows = read(DATA/"quarterly_panel.csv")
    periods = [r["period_start"] for r in rows]
    if len(periods) != len(set(periods)) or periods != sorted(periods) or set(rows[0]) != {"period_start", *definitions}:
        raise ValueError("panel schema or dates do not match metadata")
    panel = {sid:{r["period_start"]:float(r[sid]) for r in rows if r[sid]} for sid in definitions}
    obs = []
    for sid, d in definitions.items():
        s=sources[sid]
        covered=[p for p in periods if d["start_date"] <= p and end(p) <= d["end_date"]]
        if set(covered) != set(panel[sid]) or any(lag(b,1) != a for a,b in zip(covered,covered[1:])):
            raise ValueError(f"non-contiguous covered periods: {sid}")
        for r in rows:
            p, v = r["period_start"],r[sid]
            if not v:
                continue
            obs.append(dict(observation_id=oid(sid,p),release_id=RELEASE,series_id=sid,definition_version=d["definition_version"],
                 geography_id=s["geography"],period_start=p,period_end=end(p),period_type=d["period_type"],value=v,
                 unit=d["unit"],scale=d["scale"],seasonal_adjustment=d["seasonal_adjustment"],price_basis=d["price_basis"],
                 status=s["source_status"],release_date=s["release_date"],vintage=s["data_vintage"],
                 source_id=s["source_id"],raw_ref=s["raw_ref"]))
    write(bundle/"observations.csv", SCHEMAS["observations.csv"].split(","), obs)
    def val(s,p):
        return panel[s].get(p)
    def change(s,p,n,power=1):
        return pct(val(s,p), val(s,lag(p,n)),power)
    def avg(s,p,n):
        values=[val(s,lag(p,i)) for i in range(n)]
        return mean(values) if all(x is not None for x in values) else None
    # Growth rates are not appropriate for signed contributions or labor share percentages.
    level = {s for s,d in definitions.items() if d["period_type"] in {"flow_rate","index"}}
    anchors=[f"{y}-07-01" for y in (2019,2022,2023,2024,2025,2026)]
    results=[]; annual=[]; allrolling=[]
    for s,d in definitions.items():
        row={"series_id":s,"geography":sources[s]["geography"],"unit":d["unit"],
             **{quarter(p):fmt(val(s,p)) for p in anchors}}
        if s in level:
            row.update(qoq_saar_pct=fmt(change(s,LATEST,1,4)),yoy_pct=fmt(change(s,LATEST,4)),
                since_2019q3_pct=fmt(change(s,LATEST,28)),since_2022q3_pct=fmt(change(s,LATEST,16)),
                cagr_2000q3_2019q3_pct=fmt(change(s,"2019-07-01",76,1/19)),
                cagr_2010q3_2019q3_pct=fmt(change(s,"2019-07-01",36,1/9)),
                cagr_2019q3_2026q3_pct=fmt(change(s,LATEST,28,1/7)))
            a={str(y):fmt(avg(s,f"{y}-10-01",4)) for y in range(2000,2026)}
            a.update(ytd_2025q3=fmt(avg(s,"2025-07-01",3)),ytd_2026q3=fmt(avg(s,LATEST,3)),
                ytd_yoy_pct=fmt(pct(avg(s,LATEST,3),avg(s,"2025-07-01",3))),
                ttm_2025q3=fmt(avg(s,"2025-07-01",4)),ttm_2026q3=fmt(avg(s,LATEST,4)),
                ttm_yoy_pct=fmt(pct(avg(s,LATEST,4),avg(s,"2025-07-01",4))))
            annual.append({"series_id":s,"geography":sources[s]["geography"],"unit":d["unit"],**a})
        results.append(row)
        for p in panel[s]:
            allrolling.append(dict(series_id=s,period_start=p,observation_id=oid(s,p),source_id=sources[s]["source_id"],
                value=fmt(val(s,p)),qoq_saar_pct=fmt(change(s,p,1,4)) if s in level else "",
                yoy_pct=fmt(change(s,p,4)) if s in level else "",ttm_mean=fmt(avg(s,p,4)) if s in level else "",
                ttm_yoy_pct=fmt(pct(avg(s,p,4),avg(s,lag(p,4),4))) if s in level else "",
                index_2019q3=fmt(100*val(s,p)/val(s,anchors[0])) if s in level and val(s,anchors[0]) else "",
                index_2022q3=fmt(100*val(s,p)/val(s,anchors[1])) if s in level and val(s,anchors[1]) else ""))
    write(out/"rolling_q3.csv", ["series_id","geography","unit",*[quarter(p) for p in anchors],
          "qoq_saar_pct","yoy_pct","since_2019q3_pct","since_2022q3_pct","cagr_2000q3_2019q3_pct","cagr_2010q3_2019q3_pct","cagr_2019q3_2026q3_pct"],results)
    write(out/"annual_windows.csv",list(annual[0]),annual)
    write(out/"quarterly_metrics.csv",list(allrolling[0]),allrolling)
    # Real GDP uses BEA's contribution series; compare their sum with growth calculated from GDP levels.
    components=["contrib_pce","contrib_investment","contrib_net_exports","contrib_government"]
    residuals={p:change("gdp_real",p,1,4)-sum(val(s,p) for s in components) for p in periods[1:]}
    # Publisher contributions are rounded to 0.01 pp. A 0.08 pp tolerance allows rounding and published precision.
    if max(map(abs,residuals.values())) > .08:
        raise ValueError("BEA main component decomposition exceeds rounding tolerance")
    claims=[]; transforms=[]
    def claim(key, message, parents, method=None, uncertainty="Publisher estimates may be revised."):
        parent_ids=[oid(s,p) for s,p in parents]
        source_ids=sorted({sources[s]["source_id"] for s,p in parents})
        tid=f"tr_{key}" if method else ""
        if method:
            transforms.append(dict(transform_id=tid,method=method,version="1",
                code_ref="research/v2026.12/CH-01/build.py",parent_observation_ids=";".join(parent_ids),
                parameters_json=json.dumps({"latest":LATEST,"comparison":"matched quarters unless specified"})))
        claims.append(dict(claim_id=f"ch01_{key}",release_id=RELEASE,task_id="CH-01",claim_text=message,
            evidence_type="derived" if method else "observed",observation_ids=";".join(parent_ids),
            source_ids=";".join(source_ids),transform_id=tid,scope="US unless state identified",uncertainty=uncertainty,
            review_status="pending",review_note="Author prepared; maintainer review required."))
    def previous(sids, lags):
        return [(s,lag(LATEST,n)) for s in sids for n in lags]
    claim("growth",f"Real GDP Q3 2026 was {val('gdp_real',LATEST):,.3f} billion chained 2017 USD SAAR; q/q annualized {change('gdp_real',LATEST,1,4):.2f}%, YoY {change('gdp_real',LATEST,4):.2f}%; real GDI YoY {change('gdi_real',LATEST,4):.2f}%.",
          previous(["gdp_real","gdi_real"],[0,1,4]),"level and matched-period percentage change")
    claim("per_capita",f"Real GDP grew {change('gdp_real',LATEST,28):.2f}% from 2019Q3 to 2026Q3; real GDP per capita grew {change('gdp_real_pc',LATEST,28):.2f}%.",
          previous(["gdp_real","gdp_real_pc"],[0,28]),"matched-period percentage change", "Per-capita output is not distribution or household purchasing power.")
    claim("decomposition",f"Q3 2026 real GDP contributions (pp SAAR): PCE {val('contrib_pce',LATEST):.2f}; gross private investment {val('contrib_investment',LATEST):.2f}; net exports {val('contrib_net_exports',LATEST):.2f}; government {val('contrib_government',LATEST):.2f}; inventory contribution {val('contrib_inventories',LATEST):.2f} is part of investment.",
          previous(components+["contrib_inventories"],[0]),None,"Published contributions, not additive chained-dollar levels; inventory spending can be volatile.")
    claim("private_demand",f"Real private domestic final sales grew {change('private_final_sales_real',LATEST,1,4):.2f}% q/q annualized and {change('private_final_sales_real',LATEST,4):.2f}% YoY.",
          previous(["private_final_sales_real"],[0,1,4]),"matched-period percentage change")
    claim("productivity",f"From 2019Q3 to 2026Q3 nonfarm business productivity rose {change('productivity',LATEST,28):.2f}%, hours {change('hours_worked',LATEST,28):.2f}%, real hourly compensation {change('real_hourly_compensation',LATEST,28):.2f}%, and labor share index changed {change('labor_share',LATEST,28):.2f}%.",
          previous(["productivity","hours_worked","real_hourly_compensation","labor_share"],[0,28]),"matched-period percentage change","BLS nonfarm business sector; not evidence that AI caused the changes.")
    claim("labor_share",f"BLS reported nonfarm business labor share at {val('labor_share_pct',LATEST):.1f}% in Q3 2026.",
          [("labor_share_pct",LATEST)],None,"Actual share, distinct from the index; historical percentage levels not collected.")
    claim("profits",f"Corporate profits with IVA and CCAdj reached {val('corporate_profits',LATEST):,.3f} billion current USD SAAR, up {change('corporate_profits',LATEST,4):.2f}% YoY; after-tax adjusted profits rose {change('corporate_profits_after_tax',LATEST,4):.2f}% YoY.",
          previous(["corporate_profits","corporate_profits_after_tax"],[0,4]),"matched-period percentage change","Nominal profits; national-income accounting, not listed-company earnings or domestic profit margins.")
    claim("regional",f"Selected states' real GSP growth from 2019Q3 to 2026Q3: TX {change('gdp_state_real_tx',LATEST,28):.2f}%, FL {change('gdp_state_real_fl',LATEST,28):.2f}%, CA {change('gdp_state_real_ca',LATEST,28):.2f}%.",
          previous(["gdp_state_real_tx","gdp_state_real_fl","gdp_state_real_ca"],[0,28]),"matched-period percentage change","Selected states, not a ranking of all states; aggregate output not per capita.")
    write(bundle/"claims.csv",SCHEMAS["claims.csv"].split(","),claims)
    write(bundle/"transforms.csv",SCHEMAS["transforms.csv"].split(","),transforms)
    b=validate_bundle(bundle)
    snap=freeze(bundle,out/"snapshots")
    verify(snap)
    line_chart(out/"output_work.svg",panel,periods,[
         ("National accounts", [("gdp_real","Real GDP"),("gdi_real","Real GDI"),("gdp_real_pc","Real GDP/person")]),
         ("Nonfarm business sector", [("nonfarm_output","Real output"),("productivity","Output/hour"),("real_hourly_compensation","Real pay/hour"),("hours_worked","Work hours"),("labor_share","Labor share index")])])
    print(f"{len(b.series)} series; {len(b.observations)} observations; {len(b.claims)} claims; {len(b.transforms)} claim transforms")
    print(f"{len(residuals)} quarters reconciled against BEA contributions; max absolute residual {max(map(abs,residuals.values())):.4f} percentage points")
    print("Bundle validated, frozen and verified:",snap)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True,help="Fresh output directory; refuses overwrite")
    build(parser.parse_args().out)
