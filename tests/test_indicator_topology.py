"""The topology is a metadata extension of the same publication projection."""
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from tools.build_app_evidence import project, ReferenceResolver, ROOT
from tools.build_indicator_topology import build_topology
from tools.build_publication import PublicationError


class IndicatorTopologyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = project()
        cls.bundle = ReferenceResolver(ROOT).bundle

    def test_full_metadata_and_existing_selections(self):
        p = self.pack
        t = p["topology"]
        self.assertEqual(len(p["catalog"]), 152)
        self.assertEqual(len(p["selections"]), 123)
        self.assertEqual({m["metric_id"] for m in p["catalog"]},
                         {m["metric_id"] for g in t["groups"] if g["kind"] == "domain" for m in g["members"]})
        self.assertEqual(t["recorded_comparison_count"], 14)
        self.assertEqual(t["within_measure_comparison_count"], 6)
        self.assertEqual(len(t["relations"]), 8)
        self.assertEqual(sum(g["kind"] == "shared_input" for g in t["groups"]), 19)
        cleared = [r["selection"] for r in p["selections"]]
        for relation in t["relations"]:
            for dep in relation["claim_dependencies"]:
                self.assertTrue(dep["selections"])
                for selection in dep["selections"]:
                    self.assertIn(selection, cleared)
        self.assertEqual(next(r for r in t["relations"] if r["id"] == "housing-mortgage-context")["review"], "context_candidate")
        self.assertNotIn('"value":', json.dumps(t))
        self.assertNotIn('"source_ids":', json.dumps(t))

    def test_unreviewed_dependency_is_rejected(self):
        p = self.pack
        bundle = copy.deepcopy(self.bundle)
        bundle["claims"]["worker_pay_prices"]["required_fields"].append("mortgage:2026:value")
        with self.assertRaisesRegex(PublicationError, "Uncleared relationship dependency"):
            build_topology(ROOT, p["release_id"], p["catalog"], p["selections"], bundle)

    def test_manifest_hash_is_enforced(self):
        p = self.pack
        path = ROOT / "research" / p["release_id"] / "INT-01" / "hypotheses.csv"
        original = Path.read_bytes
        def corrupt(file):
            return original(file) + b"\n" if file == path else original(file)
        with patch.object(Path, "read_bytes", corrupt):
            with self.assertRaisesRegex(PublicationError, "Topology ledger hash mismatch"):
                build_topology(ROOT, p["release_id"], p["catalog"], p["selections"], self.bundle)
