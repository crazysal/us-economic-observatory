"""Offline replay of accepted chapter packs and optional local relational export."""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from tools import vintage

ROOT = Path(__file__).resolve().parents[1]


def identical(actual, expected):
    if not actual.is_file() or actual.read_bytes() != expected.read_bytes():
        raise ValueError(f"replay differs: {actual} vs {expected}")


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_exports(out, snapshots):
    """Preserve every chapter's local IDs and evidence, including missing values."""
    out.mkdir()
    for name, schema in vintage.SCHEMAS.items():
        fields = schema.split(",")
        prefix = ["chapter"] if "release_id" in fields else ["release_id", "chapter"]
        with (out / name).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=prefix + fields)
            writer.writeheader()
            for release, chapter, snapshot in snapshots:
                for row in rows(snapshot / name):
                    if row.get("release_id", release) != release:
                        raise ValueError(f"{snapshot / name}: release identity mismatch")
                    writer.writerow({**row, "release_id": release, "chapter": chapter})


def inventory_for(chapter, source, target, snapshot, processed, figures):
    counts = {name.removesuffix(".csv"): len(rows(snapshot / name))
              for name in vintage.SCHEMAS}
    obs = rows(snapshot / "observations.csv")
    rights = {r["source_id"]: r["redistribution_status"] for r in rows(snapshot / "sources.csv")}
    generated = sorted(p.name for p in target.glob("*.csv"))
    committed = sorted(p.name for p in processed.glob("*.csv"))
    return {
        "chapter": chapter, "counts": counts,
        "observation_status": dict(Counter(r["status"] for r in obs)),
        "observation_source_rights": dict(Counter(rights[r["source_id"]] for r in obs)),
        "claim_review_status": dict(Counter(r["review_status"] for r in rows(snapshot / "claims.csv"))),
        "committed_tables": committed,
        "replayed_tables": generated,
        "generated_only_tables": sorted(set(generated) - set(committed)),
        "figures": sorted(p.name for p in figures.glob("*.svg")),
        "accepted_manifest": str(source.relative_to(ROOT) / "bundle_manifest.json"),
    }


def overlap_inventory(snapshots):
    # This is an exact-key diagnostic, NOT a canonical geography/series crosswalk.
    ids = defaultdict(Counter)
    groups = defaultdict(list)
    id_fields = {"series.csv": "series_id", "sources.csv": "source_id",
                 "observations.csv": "observation_id", "transforms.csv": "transform_id",
                 "claims.csv": "claim_id"}
    for release, chapter, snapshot in snapshots:
        for name, field in id_fields.items():
            ids[name].update({r[field] for r in rows(snapshot / name)})
        for row in rows(snapshot / "observations.csv"):
            key = tuple(row[k] for k in ("series_id", "geography_id", "period_start", "period_end"))
            groups[key].append(row)
    overlaps = [rs for rs in groups.values() if len(rs) > 1]
    return {
        "unqualified_id_collisions": {name: sorted(k for k, n in counter.items() if n > 1)
                                      for name, counter in ids.items() if name == "series.csv"},
        "collision_counts": {name: sum(n > 1 for n in counter.values()) for name, counter in ids.items()},
        "exact_observation_key_groups": len(overlaps),
        "value_disagreement_groups": sum(len({Decimal(r["value"]) if r["value"] else None for r in rs}) > 1 for rs in overlaps),
        "vintage_label_disagreement_groups": sum(len({r["vintage"] for r in rs}) > 1 for rs in overlaps),
        "status_disagreement_groups": sum(len({r["status"] for r in rs}) > 1 for rs in overlaps),
    }


def replay(release, out, export=False):
    if not vintage.RELEASE.fullmatch(release):
        raise ValueError("invalid release identifier")
    source_root = ROOT / "research" / release
    packs = sorted(p.parent for p in source_root.glob("CH-*/bundle_manifest.json"))
    if not packs:
        raise ValueError(f"no committed chapter manifests in {source_root}")
    run = ROOT / "config" / "runs" / f"{release}.json"
    out.mkdir(parents=True, exist_ok=False)
    snapshots, inventory = [], []
    for source in packs:
        chapter = source.name
        target = out / chapter
        subprocess.run([sys.executable, str(source / "build.py"), "--out", str(target)],
                       cwd=ROOT, check=True)
        snapshot = target / "snapshots" / "staged" / release / chapter
        vintage.verify(snapshot)
        identical(snapshot / "manifest.json", source / "bundle_manifest.json")
        identical(snapshot / "run.json", run)
        for name in (*vintage.SCHEMAS, "preflight.json"):
            if (source / name).is_file():
                identical(snapshot / name, source / name)
        processed = ROOT / "data" / "processed" / release / chapter
        figures = ROOT / "figures" / release / chapter
        for expected in processed.glob("*.csv"):
            # Frozen panels are source inputs; normalized observations live in the snapshot.
            if expected.name == "observations.csv":
                identical(snapshot / expected.name, expected)
            elif expected.name not in {"panel.csv", "quarterly_panel.csv"}:
                identical(target / expected.name, expected)
        expected_figures = {p.name for p in figures.glob("*.svg")}
        if expected_figures != {p.name for p in target.glob("*.svg")}:
            raise ValueError(f"{chapter}: generated SVG inventory differs")
        for name in sorted(expected_figures):
            identical(target / name, figures / name)
        snapshots.append((release, chapter, snapshot))
        inventory.append(inventory_for(chapter, source, target, snapshot, processed, figures))
        print(f"{chapter}: verified manifest, committed tables and figures", flush=True)
    if export:
        write_exports(out / "export", snapshots)
    result = {"release_id": release, "scope": "local replay; not a published or integrated release",
              "chapters": inventory, "overlap_diagnostic": overlap_inventory(snapshots)}
    (out / "inventory.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Verified {len(packs)} chapter(s); inventory: {out / 'inventory.json'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release")
    parser.add_argument("--out", type=Path, required=True, help="new build directory (must not exist)")
    parser.add_argument("--export", action="store_true", help="local review CSVs, not publication-cleared")
    args = parser.parse_args()
    replay(args.release, args.out.resolve(), args.export)


if __name__ == "__main__":
    main()
