"""Release-qualified metadata projection; no observation values or new arithmetic."""
from collections import defaultdict
from hashlib import sha256
import json

from tools.build_publication import read_csv, require

HYPOTHESIS_LABELS = {
    "H01": "Output and asset valuations",
    "H02": "Capital investment and labor demand",
    "H03": "Education and immigration flows",
    "H04": "Growth and household prosperity",
    "H05": "Population and housing costs",
    "H06": "Inflation and domestic demand",
    "H07": "Data centers and physical resources",
    "H08": "Investment and capital goods imports",
    "H09": "Interest rates and credit distress",
    "H10": "Fiscal debt service and output",
    "H11": "Markets and external sustainability",
    "H12": "Regional economic differences",
}


def build_topology(root, release, catalog, selections, bundle):
    directory = root / "research" / release / "INT-01"
    manifest = json.loads((directory / "integration_manifest.json").read_text())
    def rows(filename):
        # These are textual research ledgers, not frozen observation bytes.
        raw = (directory / filename).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == manifest["input_hashes"][filename],
                f"Topology ledger hash mismatch: {filename}")
        return read_csv(directory / filename)

    known = {m["metric_id"]: m for m in catalog}
    allowed = {tuple(sorted(r["selection"].items())) for r in selections
               if r["disposition"] == "allow"}
    cleared = {r["selection"]["metric_id"] for r in selections
               if r["disposition"] == "allow" and r["selection"]["operation"] == "level"}
    def ref(mid):
        require(mid in known, f"Unknown topology indicator: {mid}")
        return {"metric_id": mid, "definition_version": known[mid]["definition_version"]}

    groups = []
    def group(kind, key, label, members, singleton=False):
        members = sorted(set(members))
        refs = [ref(mid) for mid in members]
        if len(refs) >= 2 or (singleton and refs):
            groups.append({"id": f"{kind}:{key}", "kind": kind, "label": label, "members": refs})

    domains, inputs, sectors = defaultdict(list), defaultdict(list), defaultdict(list)
    for row in rows("metrics.csv"):
        mid = row["metric_id"]
        require(mid in known and known[mid]["domain"] == row["domain"], "Topology catalog mismatch")
        domains[row["domain"]].append(mid)
        for input_ref in set(row["inputs"].split(";")) - {""}:
            inputs[input_ref].append(mid)
    for domain, members in sorted(domains.items()):
        group("domain", domain, domain, members, singleton=True)
    for n, (key, members) in enumerate(sorted((k, v) for k, v in inputs.items() if len(set(v)) >= 2), 1):
        group("shared_input", sha256(key.encode()).hexdigest()[:16], f"Shared research input {n}", members)
    comparisons = rows("relationships.csv")
    within = 0
    for row in comparisons:
        left, right = (row[k].split(":")[0] for k in ("left", "right"))
        ref(left)
        ref(right)
        if left == right:
            within += 1
        else:
            group("recorded_comparison", row["relationship_id"], row["label"], [left, right])
    hypotheses = rows("hypotheses.csv")
    require({r["test_id"] for r in hypotheses} == set(HYPOTHESIS_LABELS), "Missing hypothesis labels")
    for row in hypotheses:
        group("hypothesis", row["test_id"], HYPOTHESIS_LABELS[row["test_id"]], row["metrics"].split(";"))
    for row in rows("balance_sheet_catalog.csv"):
        sectors[row["sector"]].append(row["metric_id"])
    for sector, members in sorted(sectors.items()):
        group("balance_sheet", sector, sector, members)
    require(len({g["id"] for g in groups}) == len(groups), "Duplicate topology group")

    editorial = json.loads((root / "web" / "content" / "indicator-relationships.json").read_text())
    require(set(editorial) == {"release_id", "relations"} and editorial["release_id"] == release,
            "Relationship editorial release mismatch")
    relations = []
    def claim_dependency(cid):
        require(cid in bundle["claims"], f"Unknown reviewed claim: {cid}")
        deps = []
        for field in bundle["claims"][cid]["required_fields"]:
            mid, year, operation = field.split(":")
            sel = {**ref(mid), "year": int(year), "operation": "level"}
            if operation != "value":
                require(operation == "yoy" or operation.startswith("from_"), "Unsupported claim dependency")
                sel.update(operation="frozen_percent_change", anchor_year=int(year)-1 if operation == "yoy" else int(operation[5:]))
            require(tuple(sorted(sel.items())) in allowed, f"Uncleared relationship dependency: {cid}")
            deps.append(sel)
        require(bool(deps), "Empty claim dependency")
        return {"claim_id": cid, "selections": deps}

    role_sets = {"derivation": {"numerator", "denominator", "output"},
                 "component": {"component", "whole"}, "benchmark": {"peer"},
                 "contrast": {"peer"}, "context": {"peer"}}
    for rel in editorial["relations"]:
        require(set(rel) == {"id", "kind", "label", "why", "limits", "review", "participants", "claims"},
                "Invalid relationship fields")
        kind, review = rel["kind"], rel["review"]
        require(kind in role_sets and all(isinstance(rel[k], str) and rel[k].strip()
                for k in ("id", "label", "why", "limits")), "Invalid relationship text")
        participants = rel["participants"]
        require(len(participants) == (3 if kind == "derivation" else 2)
                and all(set(p) == {"metric_id", "role"} for p in participants)
                and len({p["metric_id"] for p in participants}) == len(participants)
                and {p["role"] for p in participants} == role_sets[kind], "Invalid relationship roles")
        ids = {p["metric_id"] for p in participants}
        claims = rel["claims"]
        require(len(set(claims)) == len(claims)
                and ((review == "definition" and kind in ("derivation", "component") and not claims)
                     or (review == "reviewed_comparison" and kind in ("benchmark", "contrast") and bool(claims))
                     or (review == "context_candidate" and kind == "context" and not claims)),
                "Invalid relationship evidence class")
        require(review == "context_candidate" or ids <= cleared, "Uncleared reviewed relationship")
        deps = [claim_dependency(cid) for cid in claims]
        require(not deps or ids <= {s["metric_id"] for d in deps for s in d["selections"]},
                "Relationship endpoints missing from reviewed dependencies")
        relations.append({**{k: v for k, v in rel.items() if k not in ("claims", "participants")},
                          "participants": [{**ref(p["metric_id"]), "role": p["role"]} for p in participants],
                          "claim_dependencies": deps})
    require(len({r["id"] for r in relations}) == len(relations), "Duplicate reviewed relationship")
    return {"schema": "indicator-topology/v1", "release_id": release,
            "recorded_comparison_count": len(comparisons), "within_measure_comparison_count": within,
            "groups": groups, "relations": relations}
