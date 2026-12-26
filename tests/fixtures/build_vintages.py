"""Generate two explicitly synthetic monthly snapshots for CLI demos and tests."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from tools.vintage import SCHEMAS

OLD = ("2000-01-01", "2000-01-31")
NEW = ("2000-03-01", "2000-03-31")


def write_table(root, name, rows):
    with (root / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=SCHEMAS[name].split(","))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def build(root: Path, *, later: bool = False, complete: bool = False) -> Path:
    """Return one independent input bundle; all data are invented, not economic facts."""
    root.mkdir(parents=True, exist_ok=False)
    release = "v2000.04" if later else "v2000.02"
    cutoff = "2000-04-04T23:59:59-07:00" if later else "2000-02-03T23:59:59-08:00"
    release_date = "2000-04-03" if later else "2000-02-03"
    available = release_date + "T20:00:00Z"
    retrieved = "2000-04-06T20:00:00Z" if later else "2000-02-05T20:00:00Z"
    data_vintage = "synthetic-revision" if later else "synthetic-initial"
    source_id = "synthetic-april" if later else "synthetic-february"
    points = [(OLD, "102"), (NEW, "112")] if later else [(OLD, "100")]
    if later and complete:
        points.insert(1, (("2000-02-01", "2000-02-29"), "106"))
    write_json(root / "run.json", {
        "schema_version": 1, "release_id": release, "cutoff": cutoff, "timezone": "America/Los_Angeles",
        "previous_release": "v2000.02" if later else None, "run_kind": "synthetic",
        "gate": "HOLD", "methodology_version": "synthetic-v1",
    })
    write_json(root / "preflight.json", {
        "schema_version": 1, "release_id": release, "chapter": "CH-01", "mode": "synthetic",
        "approval_status": "synthetic", "series": [{
            "series_id": "synthetic_widget_output", "definition_version": "1",
            "source_key": "synthetic", "selector": "WIDGETS_M",
            "geographies": ["SYNTH"], "redistribution_status": "synthetic",
            "vintage_strategy": "dated synthetic source payloads", "coverage_note": "invented monthly example only",
        }]
    })
    definition = {
        "series_id": "synthetic_widget_output", "definition_version": "1", "concept": "Synthetic widget output",
        "publisher": "Synthetic publisher", "series_code": "WIDGETS_M", "frequency": "monthly",
        "unit": "widgets", "scale": "1", "seasonal_adjustment": "NSA", "price_basis": "not_applicable",
        "geography_scope": "synthetic", "period_type": "flow", "aggregation_rule": "sum_nsa",
        "revision_policy": "dated synthetic releases", "start_date": "2000-01-01", "end_date": "2000-03-31",
    }
    write_table(root, "series.csv", [definition])
    raw_ref = "raw/widget-release.json"
    (root / "raw").mkdir()
    write_json(root / raw_ref, {"synthetic": True, "vintage": data_vintage,
                               "points": [{"period_start": p[0], "period_end": p[1], "value": v} for p, v in points]})
    source = {
        "source_id": source_id, "release_id": release, "publisher": definition["publisher"], "title": "Invented widget release",
        "series_code": definition["series_code"], "source_url": "https://example.invalid/synthetic",
        "data_access_url": "https://example.invalid/synthetic/data", "frequency": "monthly", "unit": "widgets",
        "scale": "1", "geography": "SYNTH", "seasonal_adjustment": "NSA", "price_basis": "not_applicable",
        "data_vintage": data_vintage, "release_date": release_date, "available_at_utc": available,
        "availability_ref": "https://example.invalid/synthetic/dated-release", "retrieved_at_utc": retrieved,
        "source_status": "observed" if later else "preliminary", "redistribution_status": "synthetic",
        "raw_ref": raw_ref, "sha256": hashlib.sha256((root / raw_ref).read_bytes()).hexdigest(),
        "notes": "Fictitious URL and values. Retrieval after cutoff is intentional.",
    }
    write_table(root, "sources.csv", [source])
    observations = [{
        "observation_id": f"{source_id}-{period[0]}", "release_id": release,
        "series_id": definition["series_id"], "definition_version": "1", "geography_id": "SYNTH",
        "period_start": period[0], "period_end": period[1], "period_type": "flow", "value": value,
        "unit": "widgets", "scale": "1", "seasonal_adjustment": "NSA", "price_basis": "not_applicable",
        "status": source["source_status"], "release_date": release_date, "vintage": data_vintage,
        "source_id": source_id, "raw_ref": raw_ref, "notes": "Synthetic only",
    } for period, value in points]
    write_table(root, "observations.csv", observations)
    write_table(root, "transforms.csv", [])
    write_table(root, "claims.csv", [{
        "claim_id": release + "-fixture-claim", "release_id": release, "task_id": "CH-01",
        "claim_text": "Synthetic fixture contains an invented monthly value.",
        "evidence_type": "synthetic", "observation_ids": observations[0]["observation_id"],
        "source_ids": source_id, "scope": "fixture only", "uncertainty": "not real evidence",
        "review_status": "synthetic", "review_note": "No publication",
    }])
    return root


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.output / "before")
    build(args.output / "after", later=True)
