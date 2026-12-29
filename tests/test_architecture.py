"""Conformance tests with the actual publication gate and selected history."""
import copy
import unittest

from tools.check_architecture import ArchitectureError, ReferenceResolver, load_cases


class ArchitectureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resolver = ReferenceResolver()
        cls.cases = {c["id"]: c for c in load_cases()}

    def test_all_investigation_cases_match_gate_and_alignment(self):
        # Test the actual reviewed data and the much larger unreviewed inventory.
        for c in self.cases.values():
            with self.subTest(case=c["id"]):
                result = self.resolver.resolve(c["recipe"])
                self.assertEqual(result["recipe"], c["recipe"])
                self.assertEqual(result["interpretation"], "exploratory")
                self.assertEqual(result["alignment_status"], c["expected_alignment"])
                self.assertEqual([r["disposition"] for r in result["results"]], c["expected_dispositions"])

    def test_allowed_results_are_exact_bundle_fields_and_both_endpoint_lineages(self):
        bundle = self.resolver.bundle
        for c in self.cases.values():
            for r in self.resolver.resolve(c["recipe"])["results"]:
                if r["disposition"] != "allow":
                    self.assertIsNone(r["value"])
                    self.assertIsNone(r["field_id"])
                    self.assertIsNone(r["anchor_period"])
                    self.assertIsNone(r["period"])
                    self.assertIsNone(r["observation_status"])
                    for field in ("source_ids", "observation_refs", "canonical_refs"):
                        self.assertEqual(r[field], [])
                    continue
                mid, year, field = r["field_id"].split(":")
                obs = bundle["observations"][f"{mid}:{year}"]
                self.assertEqual(r["period"], [obs["period_start"], obs["period_end"]])
                parents = [obs]
                if field != "value":
                    comp = obs["comparisons"][field]
                    self.assertEqual(comp["value"], r["value"])
                    anchor = bundle["observations"][comp["anchor_id"]]
                    self.assertEqual(r["anchor_period"], [anchor["period_start"], anchor["period_end"]])
                    parents.append(anchor)
                    self.assertEqual(r["observation_status"], comp["status"])
                else:
                    self.assertEqual(obs["value"], r["value"])
                    self.assertEqual(r["observation_status"], obs["status"])
                for result_key, bundle_key in (("source_ids", "source_refs"),
                                                ("observation_refs", "observation_refs"),
                                                ("canonical_refs", "canonical_refs")):
                    self.assertEqual(set(r[result_key]), {v for p in parents for v in p[bundle_key]})

    def test_period_alignment_and_change_of_anchor_not_stale(self):
        native = self.resolver.resolve(self.cases["housing_pay_2019"]["recipe"])
        matched = self.resolver.resolve(self.cases["housing_pay_match_rejected"]["recipe"])
        later = self.resolver.resolve(self.cases["housing_pay_2022"]["recipe"])
        self.assertNotEqual(native["results"][0]["period"], native["results"][1]["period"])
        self.assertEqual(native["results"], matched["results"])  # approved individual fields unchanged
        self.assertEqual(matched["alignment_status"], "incompatible_periods")
        self.assertNotEqual(native["results"][0]["anchor_period"], later["results"][0]["anchor_period"])
        self.assertTrue(native["results"][0]["field_id"].endswith(":from_2019"))
        self.assertTrue(later["results"][0]["field_id"].endswith(":from_2022"))

    def test_malformed_or_mixed_release_queries_fail_closed(self):
        base = self.cases["pay_cpi_matched"]["recipe"]
        for changed in (
            {"release_id": "v2027.01"}, {"schema": "investigation/v2"},
            {"alignment": "interpolate"}, {"source_url": "https://example.org"},
            {"selections": []},
        ):
            with self.subTest(changed=changed), self.assertRaises(ArchitectureError):
                self.resolver.resolve({**base, **changed})
        for change in (
            {"definition_version": 2}, {"year": True}, {"operation": "eval"},
            {"anchor_year": 2026}, {"value": 100}, {"metric_id": []},
        ):
            with self.subTest(change=change), self.assertRaises(ArchitectureError):
                recipe = copy.deepcopy(base)
                recipe["selections"][0].update(change)
                self.resolver.resolve(recipe)
        with self.assertRaises(ArchitectureError):
            self.resolver.resolve({**base, "selections": [base["selections"][0]] * 2})


if __name__ == "__main__":
    unittest.main()
