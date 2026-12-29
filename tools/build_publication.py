"""Build a self-contained, default-deny prototype from the reviewed evidence vintage."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "web" / "worker-household"
REPO = "https://github.com/crazysal/us-economic-observatory"
CHANGES = ("yoy", "from_2019", "from_2022")
DISPOSITIONS = {"allow", "blocked", "reference_only", "unavailable"}
REVIEW_FIELDS = ("period_start", "period_end", "source_refs", "observation_refs")
REQUIRED_CLAIMS = {
    "worker_pay_prices", "worker_pay_recent", "worker_grocery_prices",
    "worker_home_prices", "worker_median_income",
}


class PublicationError(ValueError):
    """An ambiguity or unsupported exposure; fail closed."""


def require(condition, message):
    if not condition:
        raise PublicationError(message)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def index(rows, key):
    out = {}
    for row in rows:
        k = key(row)
        require(k not in out, f"Duplicate key: {k}")
        out[k] = row
    return out


def refs(value):
    return value.split(";") if value else []


def number(value):
    import math
    amount = float(value)
    require(math.isfinite(amount), "Nonfinite numeric value")
    return amount


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_bundle(root: Path, release_id: str, review_rows=None, claim_rows=None):
    """No network, no regenerated full master, no changes to research economics."""
    require(re.fullmatch(r"v\d{4}\.\d{2}(?:\.\d+)?", release_id), "Invalid release ID")
    research = root / "research" / release_id
    ledger = root / "publication" / release_id
    history_path = root / "data" / "processed" / release_id / "INT-01" / "metric_history.csv"
    manifest = json.loads((research / "INT-01" / "integration_manifest.json").read_text())
    run = json.loads((root / "config" / "runs" / f"{release_id}.json").read_text())
    require(run["release_id"] == release_id and run["gate"] == "APPROVED", "Run not approved")
    require(sha(history_path) == manifest["artifacts"]["metric_history.csv"], "Frozen history hash mismatch")
    require(manifest["cutoff"] == run["cutoff"], "Cutoff mismatch")
    defs = index(read_csv(research / "INT-01" / "metrics.csv"), lambda r: r["metric_id"])
    key = lambda r: (r["metric_id"], int(r["year"]))
    history = index(read_csv(history_path), key)
    review = index(review_rows if review_rows is not None else read_csv(ledger / "first-slice-review.csv"), key)
    source_review = index(read_csv(ledger / "source-review.csv"), lambda r: r["metric_id"])
    require(set(m for m, _ in review) == set(source_review), "Review metric coverage mismatch")
    require(set(review) == {k for k in history if k[0] in source_review}, "Missing or unknown review row")

    for k, gate in review.items():
        row = history[k]
        require(gate["disposition"] in DISPOSITIONS, f"Invalid disposition {k}")
        require(all(gate[f] == row[f] for f in REVIEW_FIELDS)
                and gate["frozen_status"] == row["status"], f"Frozen lineage or status mismatch {k}")
        allowed = gate["disposition"] == "allow"
        if allowed:
            require(row["release_id"] == release_id and row["value"] and row["source_rights"] == "permitted",
                    f"Non-permitted/missing value {k}")
            require(row["source_refs"] and row["observation_refs"] and row["canonical_refs"],
                    f"Missing lineage {k}")
            require(gate["source_check"] in {"direct_exact", "derived_direct_inputs"}
                    and source_review[k[0]]["rights_disposition"] == "agency_data_only_attributed",
                    f"Original publisher not cleared {k}")
            if row["operation"] == "raw_ratio":
                # This slice has one reviewed derived metric. Require its actual parents, not merely a derived flag.
                require(k[0] == "real_ahe" and all((parent, k[1]) in review
                        and review[parent, k[1]]["disposition"] == "allow"
                        for parent in ("ahe", "cpi")), f"Derived input withheld {k}")
        for field in CHANGES:
            disposition = gate[field]
            require(disposition in {"allow", "withheld", "unavailable"}, f"Bad comparison gate {k}:{field}")
            require(bool(row[field]) == (disposition != "unavailable"), f"Comparison availability mismatch {k}:{field}")
            if disposition == "allow":
                anchor_year = int(row[field + "_anchor"].split(":")[-1])
                anchor = (k[0], anchor_year)
                expected_year = k[1] - 1 if field == "yoy" else int(field[-4:])
                require(row[field + "_anchor"] == f"{k[0]}:{expected_year}"
                        and anchor_year == expected_year and allowed and anchor in review
                        and review[anchor]["disposition"] == "allow"
                        and defs[k[0]]["change_mode"] == "pct"
                        and history[anchor]["period_basis"] == row["period_basis"],
                        f"Comparison has ineligible/incompatible anchor {k}:{field}")

    included = {m for (m, y), r in review.items() if r["disposition"] == "allow"}
    # All source/series joins resolve against committed chapter ledgers, not the broad local master.
    chapter_sources = {}
    chapter_series = {}

    def chapter_catalog(chapter, filename, id_field, cache):
        if chapter not in cache:
            cache[chapter] = index(read_csv(research / chapter / filename), lambda r: r[id_field])
        return cache[chapter]

    def series_for(metric_id):
        items = []
        for inp in refs(defs[metric_id]["inputs"]):
            chapter, series_id, scope = inp.split(":")
            series = chapter_catalog(chapter, "series.csv", "series_id", chapter_series)[series_id]
            require(scope == "US" and series["geography_scope"] == "US",
                    f"Unsupported geography: {inp}")
            items.append((chapter, series))
        return items

    metrics, observations, sources = {}, {}, {}
    for m in sorted(included):
        d = defs[m]
        sr = source_review[m]
        series_items = series_for(m)
        parents = {s["series_code"] for _, s in series_items}
        metric = {
            "metric_id": m, "definition_version": 1, "label": d["label"], "domain": d["domain"],
            "geography": "United States", "scope": sr["scope_note"],
            "frequency": series_items[0][1]["frequency"], "period_basis": d["basis"],
            "unit": d["unit"], "series_unit": d["unit"] if d["operation"] == "raw_ratio" else series_items[0][1]["unit"],
            "scale": 1, "operation": d["operation"],
            "transform": {"operation": d["operation"], "inputs": refs(d["inputs"]), "divisor": number(d["divisor"])},
            "seasonal_adjustment": series_items[0][1]["seasonal_adjustment"],
            "price_basis": "1982–84 USD/hour proxy" if d["operation"] == "raw_ratio" else
                           series_items[0][1]["price_basis"],
            "method_url": sr["direct_source_url"], "method_locator": sr["direct_locator"],
            "source_ids": [],
        }
        for k in sorted(k for k in review if k[0] == m):
            row, gate = history[k], review[k]
            allowed = gate["disposition"] == "allow"
            observation = {
                "id": f"{m}:{k[1]}", "metric_id": m, "year": k[1],
                "period_start": row["period_start"], "period_end": row["period_end"],
                "value": number(row["value"]) if allowed else None,
                "status": row["status"] if allowed else gate["disposition"],
                "parent_status": row["parent_status"] if allowed else None,
                "disposition": gate["disposition"], "reason": "" if allowed else gate["reason"],
                "source_refs": refs(row["source_refs"]) if allowed else [],
                "observation_refs": refs(row["observation_refs"]) if allowed else [],
                "canonical_refs": refs(row["canonical_refs"]) if allowed else [],
                "operation": row["operation"] if allowed else None,
                "comparisons": {},
            }
            for field in CHANGES:
                permitted = gate[field] == "allow"
                status = gate[field]
                if permitted:
                    anchor_key = (m, int(row[field + "_anchor"].split(":")[-1]))
                    status = "preliminary" if "preliminary" in (
                        row["status"], history[anchor_key]["status"]) else "derived"
                observation["comparisons"][field] = {
                    "value": number(row[field]) if permitted else None,
                    "anchor_id": row[field + "_anchor"] if permitted else None,
                    "unit": "percent", "status": status, "disposition": gate[field],
                    "reason": "" if permitted else (
                        "No eligible comparison at this period." if gate[field] == "unavailable"
                        else "One or both required observation levels are withheld."),
                }
            if allowed:
                for ref in refs(row["source_refs"]):
                    chapter, source_id = ref.split(":", 1)
                    original = chapter_catalog(chapter, "sources.csv", "source_id", chapter_sources)[source_id]
                    code = original["series_code"]
                    require(code in parents and original["redistribution_status"] == "permitted"
                            and original["release_id"] == release_id, f"Source lineage or rights failure {ref}")
                    # For a derived metric use each independently reviewed parent publisher table.
                    direct = next((s for s in source_review.values() if s["series_code"] == code
                                   and s["rights_disposition"] == "agency_data_only_attributed"), None)
                    require(direct is not None, f"No direct publisher review for {ref}")
                    record = {
                        "id": ref, "publisher": original["publisher"], "series_code": code,
                        "url": direct["direct_source_url"], "locator": direct["direct_locator"],
                        "release_date": direct["publisher_release"], "research_release_date": original["release_date"],
                        "retrieved_at_utc": original["retrieved_at_utc"], "rights": direct["rights_disposition"],
                        "rights_url": direct["rights_policy_url"],
                        "research_url": f"{REPO}/blob/main/research/{release_id}/{chapter}/sources.csv",
                        "historical_access": "Frozen research provenance includes FRED mirror access; original agency levels independently checked.",
                    }
                    if ref in sources:
                        require(sources[ref] == record, f"Source conflict: {ref}")
                    sources[ref] = record
                    if ref not in metric["source_ids"]:
                        metric["source_ids"].append(ref)
            observations[observation["id"]] = observation
        metrics[m] = metric

    claims = {}
    claim_rows = claim_rows if claim_rows is not None else read_csv(ledger / "claims.csv")
    for claim_id, claim in index(claim_rows, lambda r: r["claim_id"]).items():
        if claim["disposition"] != "allow":
            require(claim["disposition"] in DISPOSITIONS, f"Unknown claim disposition {claim_id}")
            continue
        fields = refs(claim["required_fields"])
        require(fields, f"Missing claim dependencies {claim_id}")
        for field in fields:
            m, y, name = field.split(":")
            ob = observations.get(f"{m}:{y}")
            require(ob and ob["disposition"] == "allow" and
                    (name == "value" or name in CHANGES and ob["comparisons"][name]["disposition"] == "allow"),
                    f"Claim {claim_id} depends on withheld field {field}")
        claims[claim_id] = {
            "id": claim_id, "definition_version": 1, "text": claim["claim_or_question"],
            "required_fields": fields, "guardrail": claim["interpretation_guardrail"],
            "research_refs": refs(claim["research_refs"]),
        }
    require(REQUIRED_CLAIMS <= claims.keys(), "An intended story claim is missing or withheld")
    # Only expose labels/omission reasons for wholly withheld metrics, never numeric values or restricted refs.
    omissions = [{"metric_id": m, "label": defs[m]["label"],
                  "disposition": "reference_only" if source_review[m]["rights_disposition"] == "reference_only" else "blocked",
                  "reason": next(r["reason"] for (mid, _), r in review.items() if mid == m)}
                 for m in sorted(set(source_review) - included)]
    return {
        "schema_version": 1, "release_id": release_id, "cutoff": run["cutoff"],
        "comparison_anchors": run["comparison_anchors"], "coverage": dict(Counter(r["disposition"] for r in review.values())),
        "omissions": omissions, "metrics": metrics, "observations": observations,
        "sources": sources, "claims": claims,
    }


def write_preview(bundle, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(bundle, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    (out / "worker-household.json").write_text(encoded + "\n", encoding="utf-8")
    template = (TEMPLATE / "index.html").read_text(encoding="utf-8")
    # Embed JSON safely, not executable or remotely fetched data. Preview runs from file://.
    html = template.replace("/* INLINE_CSS */", (TEMPLATE / "style.css").read_text(encoding="utf-8"))
    html = html.replace("/* INLINE_JS */", (TEMPLATE / "app.js").read_text(encoding="utf-8"))
    html = html.replace("<!-- INLINE_DATA -->", encoded.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026"))
    (out / "index.html").write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    bundle = build_bundle(ROOT, args.release)
    write_preview(bundle, args.out)
    print(f"{args.release}: {bundle['coverage']}; {len(bundle['claims'])} claims; preview {args.out / 'index.html'}")


if __name__ == "__main__":
    main()
