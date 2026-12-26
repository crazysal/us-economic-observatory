"""Local, source-agnostic observation bundles. No network I/O or acquisition."""
from __future__ import annotations

import argparse
import calendar
import csv
import hashlib
import json
import re
import shutil
import sys
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

VERSION = "1"
SCHEMAS = {
    "series.csv": "series_id,definition_version,concept,publisher,series_code,frequency,unit,scale,seasonal_adjustment,price_basis,geography_scope,period_type,aggregation_rule,revision_policy,start_date,end_date,comparable_to,break_note",
    "sources.csv": "source_id,release_id,publisher,title,series_code,source_url,data_access_url,frequency,unit,scale,geography,seasonal_adjustment,price_basis,data_vintage,release_date,available_at_utc,availability_ref,retrieved_at_utc,source_status,redistribution_status,raw_ref,sha256,notes",
    "observations.csv": "observation_id,release_id,series_id,definition_version,geography_id,period_start,period_end,period_type,value,unit,scale,seasonal_adjustment,price_basis,status,release_date,vintage,source_id,raw_ref,transform_id,notes",
    "transforms.csv": "transform_id,method,version,code_ref,parent_observation_ids,parameters_json,notes",
    "claims.csv": "claim_id,release_id,task_id,claim_text,evidence_type,observation_ids,source_ids,transform_id,scope,uncertainty,review_status,review_note",
}
REQUIRED = set(SCHEMAS) | {"run.json", "preflight.json"}
FREQUENCIES = {"daily", "weekly", "monthly", "quarterly", "annual", "fiscal_year", "academic_year", "irregular"}
PERIOD_TYPES = {"stock", "flow", "flow_rate", "rate", "index", "duration"}
STATUSES = {"observed", "preliminary", "derived", "scenario", "unavailable", "not_applicable"}
MISSING = {"unavailable", "not_applicable"}
MEASURED = {"observed", "preliminary", "derived"}
RIGHTS = {"permitted", "reference_only", "synthetic"}
SEMANTICS = ("publisher", "series_code", "frequency", "unit", "scale", "seasonal_adjustment", "price_basis", "geography_scope", "period_type", "aggregation_rule")
RELEASE = re.compile(r"v\d{4}\.(?:0[1-9]|1[0-2])(?:\.[1-9]\d*)?$")
CHAPTER = re.compile(r"CH-(?:0[1-9]|1[0-2])$")
HEX = re.compile(r"[0-9a-f]{64}$")


class ContractError(ValueError):
    """A bundle does not meet the local contract."""


def require(condition, message):
    if not condition:
        raise ContractError(message)


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ContractError(f"{path}: {exc}") from exc


def iso_date(value):
    try:
        result = date.fromisoformat(value)
        require(result.isoformat() == value, f"noncanonical date: {value}")
        return result
    except (TypeError, ValueError) as exc:
        raise ContractError(f"invalid date: {value}") from exc


def instant(value, utc=False):
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        require("T" in value and result.utcoffset() is not None, f"timestamp needs timezone: {value}")
        if utc:
            require(result.utcoffset() == timedelta(0), f"timestamp must be UTC: {value}")
        return result
    except (AttributeError, TypeError, ValueError) as exc:
        raise ContractError(f"invalid timestamp: {value}") from exc


def number(value):
    try:
        result = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ContractError(f"invalid numeric value: {value}") from exc
    require(result.is_finite(), f"nonfinite numeric value: {value}")
    return result


def https(value):
    parts = urlsplit(value)
    require(parts.scheme == "https" and parts.hostname and not parts.username and not parts.password,
            f"expected public HTTPS locator: {value}")
    # Reject obvious secret-bearing queries; publisher URLs still need human review.
    require(not re.search(r"(?:^|[&;])(?:api[_-]?key|token|access[_-]?token|signature|password|secret|sig)=", parts.query, re.I),
            f"credential-bearing URL is prohibited: {parts.netloc}")


def within(root, ref):
    p = PurePosixPath(ref)
    require(not p.is_absolute() and p.parts and ".." not in p.parts and "\\" not in ref,
            f"unsafe relative reference: {ref}")
    child = root.joinpath(*p.parts)
    require(child.resolve().is_relative_to(root.resolve()), f"reference escapes bundle: {ref}")
    require(not any(x.is_symlink() for x in (child, *child.parents) if x != root.parent and x.is_relative_to(root)),
            f"symlink not allowed: {ref}")
    return child


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def table(root, name):
    try:
        with (root / name).open(newline="", encoding="utf-8") as stream:
            reader = csv.DictReader(stream)
            require(reader.fieldnames == SCHEMAS[name].split(","), f"{name}: wrong header (schema {VERSION})")
            rows = list(reader)
    except OSError as exc:
        raise ContractError(f"{name}: {exc}") from exc
    require(all(None not in row and None not in row.values() for row in rows), f"{name}: malformed row")
    return rows


def unique(rows, fields, label):
    result = {}
    for row in rows:
        key = tuple(row[field] for field in fields)
        require(all(key), f"{label}: missing key {key}")
        require(key not in result, f"{label}: duplicate key {key}")
        result[key] = row
    return result


def ids(value):
    result = value.split(";") if value else []
    require(all(result) and len(result) == len(set(result)), f"invalid ID list: {value}")
    return result


def check_period(start, end, freq):
    require(start <= end, "observation period is reversed")
    if freq == "daily":
        require(start == end, "daily observation must cover one day")
    elif freq == "weekly":
        require(end - start == timedelta(days=6), "weekly observation must cover seven days")
    elif freq in {"monthly", "quarterly", "annual"}:
        months = {"monthly": 1, "quarterly": 3, "annual": 12}[freq]
        require(start.day == 1 and (start.month - 1) % months == 0, f"misaligned {freq} start")
        last = start.month + months - 1
        require(end == date(start.year, last, calendar.monthrange(start.year, last)[1]), f"misaligned {freq} end")
    # Fiscal, academic and irregular interval boundaries are publisher-specific and
    # must be reviewed in the localized preflight, not inferred by this library.


@dataclass
class Bundle:
    root: Path
    run: dict
    preflight: dict
    series: dict
    sources: dict
    observations: dict
    transforms: dict
    claims: dict
    files: set[str]


def validate_bundle(root: Path, *, snapshot=False):
    root = Path(root)
    require(root.is_dir() and not root.is_symlink(), f"invalid bundle directory: {root}")
    for name in REQUIRED:
        require(within(root, name).is_file(), f"missing {name}")
    run = read_json(root / "run.json")
    pf = read_json(root / "preflight.json")
    release = run.get("release_id", "")
    require(run.get("schema_version") == 1 and RELEASE.fullmatch(release), "invalid run identity/schema")
    cutoff = instant(run.get("cutoff"))
    require(bool(run.get("timezone")) and bool(run.get("methodology_version")) and bool(run.get("run_kind")),
            "run timezone/methodology/kind missing")
    try:
        require(cutoff.astimezone(ZoneInfo(run["timezone"])).utcoffset() == cutoff.utcoffset(),
                "cutoff offset does not match configured timezone")
    except ZoneInfoNotFoundError as exc:
        raise ContractError("unknown run timezone") from exc
    previous = run.get("previous_release")
    require(previous is None or (RELEASE.fullmatch(previous) and previous != release), "invalid previous release")
    chapter = pf.get("chapter", "")
    require(pf.get("schema_version") == 1 and pf.get("release_id") == release and CHAPTER.fullmatch(chapter),
            "preflight run/chapter mismatch")
    synthetic = run.get("run_kind") == "synthetic"
    if synthetic:
        require(run.get("gate") == "HOLD" and pf.get("approval_status") == "synthetic" and pf.get("mode") == "synthetic",
                "synthetic fixture must remain HOLD and be labeled synthetic")
    else:
        require(run.get("gate") == "APPROVED" and pf.get("approval_status") == "approved" and pf.get("mode") == "real",
                "real bundle blocked: require approved run and chapter preflight")
        https(pf.get("approval_ref", ""))
    definitions = unique(table(root, "series.csv"), ("series_id", "definition_version"), "series")
    sources = unique(table(root, "sources.csv"), ("source_id",), "sources")
    obs = unique(table(root, "observations.csv"), ("observation_id",), "observations")
    transforms = unique(table(root, "transforms.csv"), ("transform_id",), "transforms")
    claims = unique(table(root, "claims.csv"), ("claim_id",), "claims")
    unique(list(obs.values()), ("series_id", "definition_version", "geography_id", "period_start", "period_end"), "selected observations")
    require(definitions, "bundle must define at least one atomic series")
    require(obs, "bundle must contain at least one observation/status row")
    entries = pf.get("series")
    require(isinstance(entries, list), "preflight.series must be a list")
    resolved = unique(entries, ("series_id", "definition_version"), "preflight series")
    require(resolved.keys() == definitions.keys(), "preflight must resolve exactly the submitted definitions")
    # A release selects one semantic version per stable series_id.
    unique(list(definitions.values()), ("series_id",), "active definitions")
    for key, d in definitions.items():
        p = resolved[key]
        require(all(d[k] for k in ("concept", *SEMANTICS, "revision_policy")), f"{key}: incomplete definition")
        require(d["frequency"] in FREQUENCIES and d["period_type"] in PERIOD_TYPES, f"{key}: unrecognized atomic frequency or period type")
        require(number(d["scale"]) > 0, f"{key}: scale must be positive")
        require(d["definition_version"] != "1-proposed" and p.get("selector") == d["series_code"],
                f"{key}: discovery row or unresolved selector")
        require(isinstance(p.get("geographies"), list) and p["geographies"] and all(p["geographies"])
                and len(set(p["geographies"])) == len(p["geographies"]), f"{key}: exact geography list required")
        require(p.get("source_key") and p.get("vintage_strategy") and p.get("coverage_note"), f"{key}: preflight incomplete")
        require(p.get("redistribution_status") in RIGHTS, f"{key}: unresolved source rights")
        require((p["redistribution_status"] == "synthetic") == synthetic, f"{key}: rights/mode mismatch")
        if not synthetic:
            for field in ("definition_evidence_url", "vintage_evidence_url", "rights_evidence_url"):
                https(p.get(field, ""))
        require(iso_date(d["start_date"]) <= iso_date(d["end_date"]), f"{key}: coverage reversed")
    files = set(REQUIRED)
    for (source_id,), s in sources.items():
        require(s["release_id"] == release, f"{source_id}: wrong run")
        for field in ("publisher", "title", "series_code", "frequency", "unit", "scale", "geography",
                      "seasonal_adjustment", "price_basis", "data_vintage", "raw_ref", "availability_ref"):
            require(s[field], f"{source_id}: missing {field}")
        for field in ("source_url", "data_access_url", "availability_ref"):
            https(s[field])
        release_day = iso_date(s["release_date"])
        available = instant(s["available_at_utc"], utc=True)
        retrieved = instant(s["retrieved_at_utc"], utc=True)
        require(available <= cutoff, f"{source_id}: source released after cutoff")
        require(release_day <= available.date() + timedelta(days=1), f"{source_id}: release date inconsistent with availability")
        require(available <= retrieved, f"{source_id}: retrieval predates source availability")
        require(s["source_status"] in {"observed", "preliminary", "scenario", "unavailable", "not_applicable"}, f"{source_id}: invalid source status")
        require(s["redistribution_status"] in RIGHTS and (s["redistribution_status"] == "synthetic") == synthetic,
                f"{source_id}: source rights not resolved")
        require(s["frequency"] in FREQUENCIES and number(s["scale"]) > 0, f"{source_id}: bad frequency/scale")
        if s["raw_ref"].startswith("https://"):
            https(s["raw_ref"])
            require(not s["sha256"] or HEX.fullmatch(s["sha256"]), f"{source_id}: malformed external hash")
        else:
            require(s["redistribution_status"] in {"permitted", "synthetic"}, f"{source_id}: reference-only raw cannot be bundled")
            require(s["raw_ref"].startswith("raw/"), f"{source_id}: raw asset must be under raw/")
            raw = within(root, s["raw_ref"])
            require(raw.is_file() and HEX.fullmatch(s["sha256"]) and digest(raw) == s["sha256"],
                    f"{source_id}: missing raw asset or hash mismatch")
            files.add(s["raw_ref"])
    for (oid,), o in obs.items():
        key = (o["series_id"], o["definition_version"])
        require(o["release_id"] == release and key in definitions, f"{oid}: definition/run mismatch")
        d, p = definitions[key], resolved[key]
        s = sources.get((o["source_id"],))
        require(s is not None, f"{oid}: missing source")
        require(o["geography_id"] in p["geographies"] and s["geography"] == o["geography_id"], f"{oid}: geography mismatch")
        for field in ("unit", "scale", "seasonal_adjustment", "price_basis"):
            require(o[field] == d[field] == s[field], f"{oid}: inconsistent {field}")
        require(o["period_type"] == d["period_type"] and s["frequency"] == d["frequency"], f"{oid}: frequency/period type mismatch")
        require(s["publisher"] == d["publisher"] and s["series_code"] == d["series_code"], f"{oid}: publisher/selector mismatch")
        require(s["redistribution_status"] == p["redistribution_status"], f"{oid}: preflight/source rights mismatch")
        require(o["vintage"] == s["data_vintage"] and o["release_date"] == s["release_date"] and o["raw_ref"] == s["raw_ref"],
                f"{oid}: vintage/release/raw reference mismatch")
        start, end = iso_date(o["period_start"]), iso_date(o["period_end"])
        check_period(start, end, d["frequency"])
        require(iso_date(d["start_date"]) <= start <= end <= iso_date(d["end_date"]), f"{oid}: outside approved coverage")
        status = o["status"]
        require(status in STATUSES, f"{oid}: unknown status")
        if status in MISSING:
            require(o["value"] == "" and o["notes"] and s["source_status"] == status, f"{oid}: missingness must be blank and explained")
        else:
            number(o["value"])
            if status in MEASURED:
                require(end <= cutoff.date() and end <= iso_date(s["release_date"]), f"{oid}: observed period extends past cutoff/source release")
                require(s["source_status"] in {"observed", "preliminary"}, f"{oid}: non-observation source")
            if status in {"observed", "preliminary", "scenario"}:
                require(s["source_status"] == status, f"{oid}: source/observation status mismatch")
        require((status == "derived") == bool(o["transform_id"]), f"{oid}: derived rows need a transform, other rows must not attach one")
        if status == "derived":
            require((o["transform_id"],) in transforms, f"{oid}: unknown transform")
    # Validate transform provenance, parent existence and acyclicity. Chapter code
    # owns the math; this contract does not pretend to prove arbitrary formulas.
    for (tid,), t in transforms.items():
        require(t["method"] and t["version"] and t["code_ref"], f"{tid}: transform identity incomplete")
        parents = ids(t["parent_observation_ids"])
        require(parents and all((p,) in obs for p in parents), f"{tid}: missing parent observation")
        require(all(obs[p,]["status"] in MEASURED for p in parents), f"{tid}: non-measured parent")
        try:
            require(isinstance(json.loads(t["parameters_json"]), dict), f"{tid}: parameters must be JSON object")
        except ValueError as exc:
            raise ContractError(f"{tid}: invalid transform parameters") from exc
    visiting, done = set(), set()
    def visit(oid):
        require(oid not in visiting, f"cyclic transform lineage at {oid}")
        if oid in done:
            return
        visiting.add(oid)
        t = obs[oid,]["transform_id"]
        if t:
            for parent in ids(transforms[t,]["parent_observation_ids"]):
                visit(parent)
        visiting.remove(oid)
        done.add(oid)
    for oid, in obs:
        visit(oid)
    for (cid,), c in claims.items():
        require(c["release_id"] == release and c["task_id"] == chapter and c["claim_text"], f"{cid}: bad claim scope")
        oids, sids = ids(c["observation_ids"]), ids(c["source_ids"])
        require(all((i,) in obs for i in oids) and all((i,) in sources for i in sids), f"{cid}: broken claim lineage")
        require(oids or sids, f"{cid}: claim lacks evidence")
        require(all(obs[i,]["source_id"] in sids for i in oids), f"{cid}: claim missing observation's source")
        if c["transform_id"]:
            require((c["transform_id"],) in transforms, f"{cid}: unknown claim transform")
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() or p.is_symlink()}
    allowed = files | ({"manifest.json"} if snapshot else set())
    require(actual == allowed, f"unexpected or missing bundle files: {sorted(actual ^ allowed)}")
    return Bundle(root, run, pf, definitions, sources, obs, transforms, claims, files)


def freeze(root, output_root):
    b = validate_bundle(Path(root))
    # Synthetic bundles are confined to a separate namespace. A freeze is a local
    # staged artifact, never a final observatory publication.
    namespace = "synthetic" if b.run["run_kind"] == "synthetic" else "staged"
    dest = Path(output_root) / namespace / b.run["release_id"] / b.preflight["chapter"]
    require(not dest.exists(), f"snapshot already exists (never overwrite): {dest}")
    try:
        dest.mkdir(parents=True, exist_ok=False)
    except FileExistsError as exc:
        raise ContractError(f"snapshot already exists: {dest}") from exc
    try:
        files = {}
        for ref in sorted(b.files):
            source = within(b.root, ref)
            target = within(dest, ref)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            require(digest(source) == digest(target), f"input changed during copy: {ref}")
            files[ref] = {"sha256": digest(target), "bytes": target.stat().st_size}
        validate_bundle(dest)
        manifest = {"manifest_version": 1, "contract_version": VERSION, "release_id": b.run["release_id"],
                    "chapter": b.preflight["chapter"], "cutoff": b.run["cutoff"], "previous_release": b.run.get("previous_release"),
                    "mode": namespace, "python_version": sys.version.split()[0],
                    "implementation_sha256": digest(Path(__file__)), "files": files}
        with (dest / "manifest.json").open("x", encoding="utf-8") as stream:
            json.dump(manifest, stream, sort_keys=True, indent=2)
            stream.write("\n")
        verify(dest)
    except Exception:
        shutil.rmtree(dest)
        raise
    return dest


def verify(root):
    root = Path(root)
    b = validate_bundle(root, snapshot=True)
    m = read_json(root / "manifest.json")
    require(m.get("manifest_version") == 1 and m.get("contract_version") == VERSION, "unsupported manifest version")
    require(m.get("release_id") == b.run["release_id"] and m.get("chapter") == b.preflight["chapter"]
            and m.get("cutoff") == b.run["cutoff"] and m.get("previous_release") == b.run.get("previous_release"),
            "manifest/run identity mismatch")
    require(m.get("mode") == ("synthetic" if b.run["run_kind"] == "synthetic" else "staged"), "manifest mode mismatch")
    require(set(m.get("files", {})) == b.files, "manifest file inventory mismatch")
    for ref, metadata in m["files"].items():
        p = within(root, ref)
        require(metadata == {"sha256": digest(p), "bytes": p.stat().st_size}, f"manifest checksum/size mismatch: {ref}")
    return b


def compare(before_root, after_root, series_id, geography, old_period, new_period):
    """Absolute level changes only; preserve three source observations and their vintages."""
    before, after = verify(before_root), verify(after_root)
    require(before.preflight["chapter"] == after.preflight["chapter"], "snapshots belong to different chapters")
    require(before.run["run_kind"] == after.run["run_kind"], "cannot compare synthetic and real runs")
    require(instant(before.run["cutoff"]) < instant(after.run["cutoff"]), "comparison needs increasing cutoffs")
    for start, end in (old_period, new_period):
        require(iso_date(start) <= iso_date(end), "comparison period reversed")
    require(old_period[1] <= new_period[1], "new period must not precede old period")
    def select(b, period):
        return next((o for o in b.observations.values() if
                     (o["series_id"], o["geography_id"], o["period_start"], o["period_end"]) ==
                     (series_id, geography, *period)), None)
    old = select(before, old_period)
    revised = select(after, old_period)
    new = select(after, new_period)
    def evidence(b, row):
        if row is None:
            return None
        source = b.sources[row["source_id"],]
        return {**{k: row[k] for k in ("observation_id", "series_id", "definition_version", "geography_id", "period_start", "period_end", "value", "unit", "scale",
                                       "status", "vintage", "source_id", "release_date")},
                "available_at_utc": source["available_at_utc"], "source_url": source["source_url"]}
    result = {"series_id": series_id, "geography_id": geography, "before_release": before.run["release_id"],
              "after_release": after.run["release_id"], "old_period": list(old_period), "new_period": list(new_period),
              "as_published_old": evidence(before, old), "restated_old": evidence(after, revised),
              "later_new": evidence(after, new), "as_published_delta": None, "restated_delta": None, "revision_delta": None}
    def comparable(b1, row1, b2, row2):
        if not row1 or not row2 or row1["status"] not in MEASURED or row2["status"] not in MEASURED:
            return False
        if row1["definition_version"] != row2["definition_version"]:
            return False
        d1 = b1.series[series_id, row1["definition_version"]]
        d2 = b2.series[series_id, row2["definition_version"]]
        return all(d1[k] == d2[k] for k in SEMANTICS)
    def delta(a, b):
        return str(number(b["value"]) - number(a["value"]))
    if comparable(before, old, after, new):
        result["as_published_delta"] = delta(old, new)
    if comparable(after, revised, after, new):
        result["restated_delta"] = delta(revised, new)
    if comparable(before, old, after, revised):
        result["revision_delta"] = delta(old, revised)
    result["comparison_notes"] = [
        "Absolute level deltas in the recorded unit and scale; not growth rates.",
        "Missing, scenario or semantically incompatible observations are not subtracted.",
        "Caller chooses comparable periods; no automated calendar/fiscal/academic alignment."
    ]
    result["status"] = ("complete" if all(result[k] is not None for k in ("as_published_delta", "restated_delta", "revision_delta"))
                        else "partial_or_noncomparable")
    return result



def complete_window(root, series_id, geography, start_text, end_text):
    """Aggregate a fully covered calendar window under an explicit safe rule."""
    b = verify(root)
    d = next((d for key, d in b.series.items() if key[0] == series_id), None)
    require(d is not None, f"unknown series: {series_id}")
    freq, rule = d["frequency"], d["aggregation_rule"]
    require(freq in {"monthly", "quarterly"}, "window requires monthly or quarterly atomic series")
    start, end = iso_date(start_text), iso_date(end_text)
    require(start <= end, "window is reversed")
    months = 1 if freq == "monthly" else 3
    selected = {(o["period_start"], o["period_end"]): o for o in b.observations.values()
                if o["series_id"] == series_id and o["geography_id"] == geography}
    rows = []
    cursor = start
    while cursor <= end:
        require(cursor.day == 1 and (cursor.month - 1) % months == 0, "window boundary is not aligned")
        last_month = cursor.month + months - 1
        last = date(cursor.year, last_month, calendar.monthrange(cursor.year, last_month)[1])
        require(last <= end, "window ends with a partial period")
        row = selected.get((cursor.isoformat(), last.isoformat()))
        require(row is not None and row["status"] in MEASURED, f"window lacks measured period {cursor}")
        rows.append(row)
        cursor = last + timedelta(days=1)
    values = [number(r["value"]) for r in rows]
    if rule == "sum_nsa" and d["period_type"] == "flow" and d["seasonal_adjustment"] == "NSA":
        result = sum(values)
    elif rule == "mean_saar" and d["period_type"] == "flow_rate" and d["seasonal_adjustment"] == "SAAR":
        result = sum(values) / len(values)
    elif rule == "end_period" and d["period_type"] == "stock":
        result = values[-1]
    else:
        raise ContractError("aggregation_rule is not a supported safe rule for this definition")
    return {"release_id": b.run["release_id"], "series_id": series_id, "geography_id": geography,
            "period_start": start_text, "period_end": end_text, "frequency": freq, "aggregation_rule": rule,
            "value": str(result), "unit": d["unit"], "scale": d["scale"],
            "status": "derived", "contains_preliminary": any(r["status"] == "preliminary" for r in rows),
            "parent_observation_ids": [r["observation_id"] for r in rows],
            "source_ids": sorted({r["source_id"] for r in rows}),
            "vintages": sorted({r["vintage"] for r in rows})}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("validate", "freeze", "verify"):
        command = sub.add_parser(action)
        command.add_argument("bundle", type=Path)
        if action == "freeze":
            command.add_argument("output_root", type=Path)
    command = sub.add_parser("compare")
    command.add_argument("before", type=Path)
    command.add_argument("after", type=Path)
    command.add_argument("--series", required=True)
    command.add_argument("--geography", required=True)
    command.add_argument("--old-period", nargs=2, required=True, metavar=("START", "END"))
    command.add_argument("--new-period", nargs=2, required=True, metavar=("START", "END"))
    command = sub.add_parser("window")
    command.add_argument("bundle", type=Path)
    command.add_argument("--series", required=True)
    command.add_argument("--geography", required=True)
    command.add_argument("--period", nargs=2, required=True, metavar=("START", "END"))
    args = parser.parse_args(argv)
    try:
        if args.action == "validate":
            b = validate_bundle(args.bundle)
            print(f"VALID {b.run['release_id']}/{b.preflight['chapter']}: {len(b.observations)} observations/status rows")
        elif args.action == "freeze":
            print(f"FROZEN {freeze(args.bundle, args.output_root)}")
        elif args.action == "verify":
            b = verify(args.bundle)
            print(f"VERIFIED {b.run['release_id']}/{b.preflight['chapter']}")
        elif args.action == "compare":
            print(json.dumps(compare(args.before, args.after, args.series, args.geography, args.old_period, args.new_period), indent=2))
        else:
            print(json.dumps(complete_window(args.bundle, args.series, args.geography, *args.period), indent=2))
        return 0
    except (ContractError, OSError, KeyError, TypeError, ValueError) as exc:
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
