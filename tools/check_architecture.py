"""Offline ARCH-01 conformance resolver. Not a serving API or new publication gate.

Numeric values come only from the existing v1 publication adapter. Metadata and
review ledgers are read locally only to diagnose known vs unreviewed/withheld
selections. No novel arithmetic, raw values, new approvals or catalog export.
"""
from __future__ import annotations

import json
from pathlib import Path

from tools.build_publication import ROOT, build_bundle, read_csv, index

SCHEMA = "investigation/v1"
RELEASE = "v2026.12"  # Reference subset, not a dynamic release selector.
OPERATIONS = {
    "level", "frozen_percent_change", "indexed_change", "rolling_window",
    "aggregate", "lead_lag", "association", "event_window",
}
ENABLED = {"level", "frozen_percent_change"}


class ArchitectureError(ValueError):
    """Malformed/unsupported contract version, not an economic result."""


def require(condition, reason):
    if not condition:
        raise ArchitectureError(reason)


def validate_recipe(recipe):
    """Validate exact contract fields; no arbitrary code, source URL or paths."""
    require(isinstance(recipe, dict) and set(recipe) == {
        "schema", "release_id", "alignment", "selections"}, "Invalid recipe fields")
    require(recipe["schema"] == SCHEMA and recipe["release_id"] == RELEASE,
            "Unsupported contract or evidence release")
    require(recipe["alignment"] in ("native", "same_period"), "Invalid alignment")
    selections = recipe["selections"]
    require(isinstance(selections, list) and bool(selections), "Selection list required")
    for s in selections:
        base = {"metric_id", "definition_version", "year", "operation"}
        require(isinstance(s, dict) and base <= s.keys(), "Invalid selection fields")
        require(isinstance(s["metric_id"], str) and bool(s["metric_id"]), "Invalid metric ID")
        require(type(s["definition_version"]) is int and s["definition_version"] == 1,
                "Unsupported definition version")
        require(type(s["year"]) is int and 1 <= s["year"] <= 9999, "Invalid year")
        require(isinstance(s["operation"], str) and s["operation"] in OPERATIONS,
                "Unknown operation")
        if s["operation"] == "frozen_percent_change":
            require(set(s) == base | {"anchor_year"} and type(s["anchor_year"]) is int
                    and 1 <= s["anchor_year"] < s["year"], "Exact earlier anchor required")
        else:
            require(set(s) == base, "Unexpected selection fields")
    fingerprints = [json.dumps(s, sort_keys=True) for s in selections]
    require(len(set(fingerprints)) == len(fingerprints), "Duplicate selection")


class ReferenceResolver:
    """Local proof against existing inventory plus publication bundle, not WEB-02."""

    def __init__(self, root: Path = ROOT):
        # The adapter checks frozen hash, provenance, rights and derived parents.
        self.bundle = build_bundle(root, RELEASE)
        research = root / "research" / RELEASE / "INT-01"
        self.definitions = {r["metric_id"] for r in read_csv(research / "metrics.csv")}
        # Inventory keys only: never use an unapproved raw history value.
        history = root / "data" / "processed" / RELEASE / "INT-01" / "metric_history.csv"
        self.slots = {(r["metric_id"], int(r["year"])) for r in read_csv(history)}
        self.review = index(read_csv(root / "publication" / RELEASE / "first-slice-review.csv"),
                            lambda r: (r["metric_id"], int(r["year"])))

    @staticmethod
    def empty(selection, disposition, reason):
        return {
            "selection": dict(selection), "disposition": disposition,
            "reason": reason, "observation_status": None, "value": None,
            "unit": None, "period": None, "anchor_period": None,
            "field_id": None, "source_ids": [], "observation_refs": [], "canonical_refs": [],
        }

    @staticmethod
    def interval(obs):
        return [obs["period_start"], obs["period_end"]]

    def select(self, s):
        mid, year, op = s["metric_id"], s["year"], s["operation"]
        key = (mid, year)
        if mid not in self.definitions:
            return self.empty(s, "unknown_measure", "No exact measure in this release.")
        if key not in self.slots:
            return self.empty(s, "unavailable", "Exact selected slot absent.")
        gate = self.review.get(key)
        if not gate:
            return self.empty(s, "not_reviewed", "No numeric review for this slot.")
        if gate["disposition"] != "allow":
            return self.empty(s, gate["disposition"], "Slot not cleared for numeric display.")
        obs = self.bundle["observations"].get(f"{mid}:{year}")
        require(obs and obs["disposition"] == "allow" and obs["value"] is not None,
                "Allowed slot missing from reviewed bundle")
        if op not in ENABLED:
            return self.empty(s, "operator_not_enabled", "Operation requires separate approval.")
        anchor = None
        field = "value"
        value, unit, status = obs["value"], self.bundle["metrics"][mid]["unit"], obs["status"]
        if op == "frozen_percent_change":
            base = s["anchor_year"]
            anchor_gate = self.review.get((mid, base))
            if (mid, base) not in self.slots:
                return self.empty(s, "unavailable", "Exact anchor slot absent.")
            if not anchor_gate or anchor_gate["disposition"] != "allow":
                return self.empty(s, "withheld", "Exact anchor not cleared.")
            # YoY takes precedence; the alternate fixed-baseline field, where
            # available, remains a distinct reviewed field in publication v1.
            candidates = (["yoy"] if base == year - 1 else []) + (
                [f"from_{base}"] if base in (2019, 2022) else [])
            field = next((f for f in candidates
                          if obs["comparisons"][f]["disposition"] == "allow"), None)
            if not candidates:
                return self.empty(s, "operator_not_enabled", "No reviewed operation for this anchor.")
            if field is None:
                return self.empty(s, "withheld", "Requested comparison field not cleared.")
            comparison = obs["comparisons"][field]
            require(comparison["anchor_id"] == f"{mid}:{base}" and comparison["value"] is not None,
                    "Reviewed comparison anchor mismatch")
            anchor = self.bundle["observations"].get(comparison["anchor_id"])
            require(anchor and anchor["disposition"] == "allow" and anchor["value"] is not None,
                    "Comparison anchor missing from reviewed bundle")
            value, unit, status = comparison["value"], comparison["unit"], comparison["status"]
        parents = [obs] + ([anchor] if anchor else [])
        def collect(k):
            return sorted({ref for p in parents for ref in p[k]})
        result = self.empty(s, "allow", "")
        result.update(value=value, unit=unit, observation_status=status,
                      period=self.interval(obs), anchor_period=self.interval(anchor) if anchor else None,
                      field_id=f"{mid}:{year}:{field}", source_ids=collect("source_refs"),
                      observation_refs=collect("observation_refs"), canonical_refs=collect("canonical_refs"))
        require(set(result["source_ids"]) <= self.bundle["sources"].keys(), "Unresolved reviewed source")
        return result

    def resolve(self, recipe):
        validate_recipe(recipe)
        results = [self.select(s) for s in recipe["selections"]]
        if any(r["disposition"] != "allow" for r in results):
            alignment = "incomplete"
        elif recipe["alignment"] == "native":
            alignment = "native"
        else:
            periods = {(tuple(r["period"]), tuple(r["anchor_period"] or ())) for r in results}
            alignment = "matched" if len(periods) == 1 else "incompatible_periods"
        # 'matched' is ONLY time alignment, never proof of semantic equivalence.
        return {
            "schema": "investigation-result/v1", "release_id": RELEASE,
            "cutoff": self.bundle["cutoff"], "recipe": recipe,
            "alignment_status": alignment, "interpretation": "exploratory", "results": results,
        }


def load_cases(root=ROOT):
    return json.loads((root / "docs" / "arch-01" / "investigations.v1.json").read_text())["cases"]


def main():
    resolver = ReferenceResolver()
    for case in load_cases():
        result = resolver.resolve(case["recipe"])
        actual = [r["disposition"] for r in result["results"]]
        require(actual == case["expected_dispositions"], f"Disposition mismatch: {case['id']}")
        require(result["alignment_status"] == case["expected_alignment"],
                f"Alignment mismatch: {case['id']}")
        # No numeric output: report conformance, not a new evidence product.
        print(f"{case['id']}: {result['alignment_status']} · {', '.join(actual)}")
    print("ARCH-01 reference cases conformed; no new data/operation clearance.")


if __name__ == "__main__":
    main()
