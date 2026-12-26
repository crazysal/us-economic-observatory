"""Offline FND-01 structural and spot arithmetic checks, not source/API verification."""
import csv
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "research/v2026.12/FND-01"

def rows(path, key):
    with path.open(newline="", encoding="utf-8") as stream:
        records = list(csv.DictReader(stream))
    assert records and len({r[key] for r in records}) == len(records), f"duplicate {key}: {path}"
    assert all(None not in r and None not in r.values() and r[key] for r in records), path
    return records

def https(url):
    parsed = urlsplit(url)
    assert parsed.scheme == "https" and parsed.netloc and not parsed.username and not parsed.password, url

sources = rows(ROOT / "config/source_catalog.csv", "source_key")
series = rows(ROOT / "config/series_catalog.csv", "series_id")
claims = rows(PACK / "inherited_claim_audit.csv", "claim_id")
gaps = rows(PACK / "open_gaps.csv", "gap_id")
checks = rows(PACK / "metadata_checks.csv", "series_code")
source_keys = {r["source_key"] for r in sources}
chapters = {f"CH-{i:02}" for i in range(1, 13)}
assert {r["chapter"] for r in series} == chapters
assert all(r["source_key"] in source_keys for r in series)
assert all(r["redistribution_status"] == "reference_only_pending_review" for r in sources + series)
for s in sources:
    https(s["source_url"])
    assert s["typical_lag"] and s["vintage_route"] and s["discovery_checked_date"] == "2026-12-26"
for s in series:
    https(s["source_url"])
    assert s["series_code_or_table_selector"] and s["comparability_note"] and s["aggregation_rule"]
    assert s["selector_kind"] in {"family", "atomic_proposal", "derived_spec"}
    assert s["locator_status"] in {"alternate_id_title_checked", "specific_release_locator_checked", "table_selector_pending"}
    assert s["ingestion_status"] == "HOLD" and s["vintage_status"] == "strategy_identified_exact_archive_pending"
    assert not s["coverage_start"] and not s["coverage_end"]
    if s["period_type"] == "mixed":
        assert s["selector_kind"] == "family"
    if s["locator_status"] == "alternate_id_title_checked":
        assert s["metadata_evidence_url"]
    for url in filter(None, s["metadata_evidence_url"].split(";")):
        https(url)
for c in claims:
    assert c["disposition"] in {"supported","supported_with_correction","partial","unverified","hypothesis","contradicted"}
    assert c["review_status"] == "author_triaged_pending_independent_review"
    assert c["release_id"] == "v2026.12" and c["checked_date"] == "2026-12-26"
    assert all(c[k] for k in ("audit_finding","locator_or_check","next_action","source_urls"))
    for url in c["source_urls"].split(";"):
        https(url)
for g in gaps:
    assert g["chapter"] in chapters | {"ALL"} and g["resolution_or_fallback"] and g["gate_impact"]
for c in checks:
    https(c["url"])
    assert c["checked_date"] == "2026-12-26" and c["discovery_status"] in {"page_returned","unresolved"}

# Explicitly limited to reproducing inherited-claim arithmetic, not collecting data.
assert 356165 + 423078 + 31135 + 335785 == 1146163
non_opt = 1146163 - 335785
prior_non_opt = 1177766 - 294253
assert round((Decimal(non_opt) / Decimal(prior_non_opt) - 1) * 100, 2) == Decimal("-8.28")
assert round((Decimal(228123) / Decimal(277118) - 1) * 100, 1) == Decimal("-17.7")
msft = 115948 - 49270 + 39367
assert msft == 106045
assert 175670 + 131953 + 83055 + msft == 496723
assert json.loads((ROOT / "config/runs/v2026.12.json").read_text())["gate"] == "HOLD"
for template in ("config/series_template.csv","data/sources_template.csv","data/observations_template.csv","research/claims_template.csv"):
    with (ROOT / template).open(newline="") as stream:
        assert len(list(csv.reader(stream))) == 1, template

print(f"PASS catalog: {len(sources)} unique source families; {len(series)} proposed metric rows; 12 chapters; all source references valid")
print("Selector types:", dict(Counter(r["selector_kind"] for r in series)))
print("Locator status:", dict(Counter(r["locator_status"] for r in series)))
print(f"PASS audit: {len(claims)} claim groups; {len(gaps)} open gaps; {len(checks)} direct metadata checks")
print("Claim dispositions:", dict(Counter(r["disposition"] for r in claims)))
print("PASS spot arithmetic: IIE totals, non-OPT YoY, new-enrollment YoY, calendarized cash CapEx")
print("PASS run/ingestion HOLD, no observation or source-register template rows, citation-only redistribution")
print("LIMIT: offline structure/arithmetic only; no URL uptime, full selector, rights, source vintage or independent review certification")
