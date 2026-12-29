"""Validate the real guide at the browser publication boundary."""
import copy
import unittest
from tools.build_app_evidence import project, validate_indicator_guide
from tools.build_publication import PublicationError


class IndicatorGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = project()

    def test_guide_partitions_release_and_keeps_exact_clearance(self):
        pack = self.pack
        guide = pack["content"]["indicator_guide"]
        self.assertEqual(len(pack["catalog"]), 152)
        self.assertEqual(len(pack["selections"]), 123)
        self.assertEqual(set(guide["profiles"]), {
            "cpi", "food_cpi", "ahe", "real_ahe", "house_hpi", "median_income"})
        self.assertEqual([sum(m["domain"] in g["domains"] for m in pack["catalog"])
                          for g in guide["groups"]], [29, 36, 19, 20, 37, 11])

    def test_rejects_uncleared_profiles_and_unexpected_numeric_fields(self):
        guide = copy.deepcopy(self.pack["content"]["indicator_guide"])
        guide["profiles"]["od_new"] = guide["profiles"]["cpi"]
        with self.assertRaisesRegex(PublicationError, "cleared definition"):
            validate_indicator_guide(guide, self.pack["catalog"], self.pack["selections"])
        del guide["profiles"]["od_new"]
        guide["profiles"]["cpi"]["value"] = 1
        with self.assertRaisesRegex(PublicationError, "Invalid indicator profile fields"):
            validate_indicator_guide(guide, self.pack["catalog"], self.pack["selections"])

    def test_rejects_duplicate_domains_and_wrong_release(self):
        guide = copy.deepcopy(self.pack["content"]["indicator_guide"])
        guide["groups"][1]["domains"].append("Prices")
        with self.assertRaisesRegex(PublicationError, "partition"):
            validate_indicator_guide(guide, self.pack["catalog"], self.pack["selections"])
        guide["groups"][1]["domains"].pop()
        guide["release_id"] = "v2099.01"
        with self.assertRaisesRegex(PublicationError, "release mismatch"):
            validate_indicator_guide(guide, self.pack["catalog"], self.pack["selections"])
