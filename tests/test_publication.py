"""Exercise the real publication boundary, including failure and absence paths."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools.build_publication import ROOT, PublicationError, build_bundle, read_csv, write_preview

RELEASE = "v2026.12"
LEDGER = ROOT / "publication" / RELEASE


class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review = read_csv(LEDGER / "first-slice-review.csv")
        cls.claims = read_csv(LEDGER / "claims.csv")
        cls.bundle = build_bundle(ROOT, RELEASE)

    def test_every_numeric_field_matches_reviewed_frozen_history(self):
        history = {(r["metric_id"], r["year"]): r for r in read_csv(
            ROOT / "data" / "processed" / RELEASE / "INT-01" / "metric_history.csv")}
        allowed = 0
        comparisons = 0
        for review in self.review:
            key = (review["metric_id"], review["year"])
            obs = self.bundle["observations"].get(":".join(key))
            frozen = history[key]
            if review["disposition"] == "allow":
                allowed += 1
                self.assertIsNotNone(obs)
                self.assertEqual(obs["value"], float(frozen["value"]))
                self.assertEqual(obs["status"], frozen["status"])
                self.assertTrue(obs["canonical_refs"])
                self.assertTrue(set(obs["source_refs"]) <= self.bundle["sources"].keys())
            elif obs:
                self.assertIsNone(obs["value"])
                self.assertEqual(obs["source_refs"], [])
                self.assertEqual(obs["canonical_refs"], [])
                self.assertEqual(obs["observation_refs"], [])
            for field in ("yoy", "from_2019", "from_2022"):
                if review[field] == "allow":
                    comparisons += 1
                    comp = obs["comparisons"][field]
                    self.assertEqual(comp["value"], float(frozen[field]))
                    self.assertEqual(comp["anchor_id"], frozen[field + "_anchor"])
                    self.assertIsNotNone(self.bundle["observations"][comp["anchor_id"]]["value"])
                elif obs:
                    self.assertIsNone(obs["comparisons"][field]["value"])
                    self.assertIsNone(obs["comparisons"][field]["anchor_id"])
        self.assertEqual((allowed, comparisons), (42, 101))
        self.assertNotIn("mortgage", self.bundle["metrics"])
        self.assertNotIn("mortgage_payment", self.bundle["metrics"])
        self.assertEqual(self.bundle["observations"]["median_income:2026"]["disposition"], "unavailable")
        self.assertIsNone(self.bundle["observations"]["median_income:2025"]["comparisons"]["from_2019"]["value"])

    def test_missing_gate_and_mismatched_lineage_fail_closed(self):
        with self.assertRaisesRegex(PublicationError, "Missing or unknown review row"):
            build_bundle(ROOT, RELEASE, review_rows=self.review[1:])
        changed = copy.deepcopy(self.review)
        allowed = next(r for r in changed if r["disposition"] == "allow")
        allowed["observation_refs"] = ""
        with self.assertRaisesRegex(PublicationError, "lineage or status mismatch"):
            build_bundle(ROOT, RELEASE, review_rows=changed)

    def test_blocked_value_and_unreviewed_comparison_cannot_be_promoted(self):
        changed = copy.deepcopy(self.review)
        ref = next(r for r in changed if r["metric_id"] == "mortgage")
        ref["disposition"] = "allow"
        with self.assertRaisesRegex(PublicationError, "Non-permitted/missing value"):
            build_bundle(ROOT, RELEASE, review_rows=changed)
        changed = copy.deepcopy(self.review)
        median = next(r for r in changed if r["metric_id"] == "median_income" and r["year"] == "2025")
        median["from_2019"] = "allow"
        with self.assertRaisesRegex(PublicationError, "ineligible/incompatible anchor"):
            build_bundle(ROOT, RELEASE, review_rows=changed)

    def test_claim_dependency_gate(self):
        changed = copy.deepcopy(self.claims)
        allowed = next(r for r in changed if r["disposition"] == "allow")
        allowed["required_fields"] += ";mortgage:2026:value"
        with self.assertRaisesRegex(PublicationError, "depends on withheld field"):
            build_bundle(ROOT, RELEASE, claim_rows=changed)

    def test_baseline_changes_the_housing_interpretation(self):
        # Regression for a narrative defect identified while building the story;
        # compare accepted values, not invented arithmetic fixtures.
        obs = self.bundle["observations"]
        for base, hpi_outpaced_wages in (("from_2019", True), ("from_2022", False)):
            hpi = obs["house_hpi:2026"]["comparisons"][base]["value"]
            pay = obs["ahe:2026"]["comparisons"][base]["value"]
            self.assertEqual(hpi > pay, hpi_outpaced_wages)

    def test_preview_deterministic_embedded_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            first, second = Path(directory) / "one", Path(directory) / "two"
            write_preview(self.bundle, first)
            write_preview(self.bundle, second)
            for filename in ("index.html", "worker-household.json"):
                self.assertEqual((first / filename).read_bytes(), (second / filename).read_bytes())
            html = (first / "index.html").read_text()
            encoded = html.split('<script id="evidence-data" type="application/json">')[1].split("</script>")[0]
            self.assertEqual(json.loads(encoded), self.bundle)
            self.assertNotIn("src_pmms_30yr", html)
            self.assertNotIn("INLINE_DATA", html)


if __name__ == "__main__":
    unittest.main()
