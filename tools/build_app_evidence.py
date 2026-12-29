"""Project the reviewed evidence into a deterministic, browser-safe app bundle.

No raw or unreviewed values/locators leave the publication gate. ARCH-01's
reference resolver supplies the actual reviewed selection results, including
exact periods and both endpoint lineages. Catalog metadata is limited to own
integrated identifiers, labels, domains and selected-slot availability.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from tools.check_architecture import ReferenceResolver, RELEASE
from tools.build_publication import ROOT, read_csv, require
from tools.build_indicator_topology import build_topology


def validate_indicator_guide(guide, catalog, selections):
    """Only release-qualified editorial text may enter the profile projection."""
    require(isinstance(guide, dict) and set(guide) == {"release_id", "groups", "profiles"},
            "Invalid indicator guide fields")
    require(guide["release_id"] == RELEASE, "Indicator guide release mismatch")
    groups = guide["groups"]
    nonempty_text = lambda value: isinstance(value, str) and bool(value.strip())
    require(isinstance(groups, list) and bool(groups), "Missing indicator groups")
    for group in groups:
        require(isinstance(group, dict) and set(group) == {"id", "label", "description", "domains"}
                and all(nonempty_text(group[k]) for k in ("id", "label", "description"))
                and isinstance(group["domains"], list) and bool(group["domains"])
                and all(nonempty_text(d) for d in group["domains"]), "Invalid indicator group")
    domains = [domain for group in groups for domain in group["domains"]]
    require(len({g["id"] for g in groups}) == len(groups), "Duplicate indicator group")
    require(len(domains) == len(set(domains)) and set(domains) == {m["domain"] for m in catalog},
            "Indicator groups must partition catalog domains")
    allowed = {r["selection"]["metric_id"] for r in selections
               if r["selection"]["operation"] == "level" and r["disposition"] == "allow"}
    text_fields = {"title", "kind", "population", "meaning", "why", "reading", "limits"}
    require(isinstance(guide["profiles"], dict), "Invalid indicator profiles")
    for mid, profile in guide["profiles"].items():
        require(isinstance(profile, dict) and set(profile) == text_fields | {"definition_version"}
                and all(nonempty_text(profile[k]) for k in text_fields)
                and profile["kind"] in ("Price index", "Earnings", "Income"),
                "Invalid indicator profile fields")
        require(mid in allowed and type(profile["definition_version"]) is int and profile["definition_version"] == 1,
                "Indicator profile must reference a cleared definition")


def project(root=ROOT):
    resolver = ReferenceResolver(root)
    bundle = resolver.bundle
    defs = read_csv(root / "research" / RELEASE / "INT-01" / "metrics.csv")
    catalog, selections = [], []
    for d in defs:
        mid = d["metric_id"]
        years = sorted(y for m, y in resolver.slots if m == mid)
        slots, denied_comparisons = [], []
        for year in years:
            selection = dict(metric_id=mid, definition_version=1, year=year, operation="level")
            result = resolver.select(selection)
            slots.append({"year": year, "disposition": result["disposition"], "period": result["period"]})
            if result["disposition"] != "allow":
                continue
            selections.append(result)
            # Include only exact already-reviewed comparisons. No arithmetic.
            for anchor in years:
                if anchor >= year:
                    continue
                result = resolver.select({**selection, "operation": "frozen_percent_change",
                                          "anchor_year": anchor})
                if result["disposition"] == "allow":
                    selections.append(result)
                else:
                    denied_comparisons.append({"year": year, "anchor_year": anchor,
                                               "disposition": result["disposition"]})
        metric = bundle["metrics"].get(mid)
        catalog.append({
            "metric_id": mid, "definition_version": 1, "label": d["label"],
            "domain": d["domain"], "period_basis": d["basis"], "slots": slots, "denied_comparisons": denied_comparisons,
            "definition": ({k: metric[k] for k in (
                "scope", "unit", "geography", "frequency", "seasonal_adjustment", "price_basis",
                "method_url", "method_locator")} if metric else None),
        })
    # Editorial content is data-only, points to canonical metric IDs. No copied values.
    content = json.loads((root / "web" / "content" / "explorer.json").read_text())
    require(content["schema"] == "explorer-content/v1", "Unknown content schema")
    require(all(item["metric_id"] in resolver.definitions for item in content["entry_points"]),
            "Unknown editorial measure")
    require(set(content["aliases"]) <= resolver.definitions, "Unknown alias measure")
    guide = content.get("indicator_guide")
    if guide is not None:
        validate_indicator_guide(guide, catalog, selections)
    investigations = content.get("investigations", [])
    ids = {item["id"] for item in investigations}
    require(len(ids) == len(investigations), "Duplicate curated investigation")
    for item in investigations:
        require(set(item["related"]) <= ids - {item["id"]}, "Unknown related investigation")
        recipe = item["recipe"]
        require(1 <= len(recipe["selections"]) <= 24, "Curated investigation size")
        resolved = resolver.resolve(recipe)
        require(all(r["disposition"] == "allow" for r in resolved["results"]),
                f"Curated investigation contains uncleared evidence: {item['id']}")
    return {"schema": "app-evidence/v1", "release_id": RELEASE, "cutoff": bundle["cutoff"],
            "catalog": catalog, "selections": selections, "sources": bundle["sources"],
            "content": content,
            "topology": build_topology(root, RELEASE, catalog, selections, bundle)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    pack = project()
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / "v2026.12.json"
    path.write_text(json.dumps(pack, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                               allow_nan=False) + "\n", encoding="utf-8")
    (args.out / "index.json").write_text(json.dumps({
        "schema": "app-releases/v1", "releases": [
            {"release_id": pack["release_id"], "cutoff": pack["cutoff"], "asset": path.name}
        ]}, indent=2) + "\n")
    print(f"{len(pack['catalog'])} metadata definitions, {len(pack['selections'])} reviewed selections")


if __name__ == "__main__":
    main()
