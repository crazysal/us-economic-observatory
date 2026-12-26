"""Behavior that matters for local exports and future chart reuse."""
import csv
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from tests.fixtures.build_vintages import build
from tools.replay_release import identical, overlap_inventory, write_exports
from tools.charting import Figure


class ReplayTests(unittest.TestCase):
    def test_export_preserves_local_id_collisions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bundle = build(root / "fixture")
            # A second chapter can legitimately refer to the same publisher series/rows.
            release = "v2000.02"
            snapshots = [(release, "CH-01", bundle), (release, "CH-02", bundle)]
            out = root / "export"
            write_exports(out, snapshots)
            with (out / "observations.csv").open(newline="") as stream:
                records = list(csv.DictReader(stream))
            qualified = {(r["release_id"], r["chapter"], r["observation_id"]) for r in records}
            self.assertEqual(len(qualified), len(records))
            self.assertEqual({r["chapter"] for r in records}, {"CH-01", "CH-02"})
            with (out / "sources.csv").open(newline="") as stream:
                sources = {(r["release_id"], r["chapter"], r["source_id"]) for r in csv.DictReader(stream)}
            self.assertTrue(all((r["release_id"], r["chapter"], r["source_id"]) in sources for r in records))
            diagnostic = overlap_inventory(snapshots)
            self.assertTrue(diagnostic["exact_observation_key_groups"])
            self.assertFalse(diagnostic["value_disagreement_groups"])
            with self.assertRaises(FileExistsError):
                write_exports(out, snapshots)

    def test_byte_comparison_detects_tampered_or_missing_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            expected, actual = root / "expected", root / "actual"
            expected.write_text("original")
            with self.assertRaises(ValueError):
                identical(actual, expected)
            actual.write_text("original")
            identical(actual, expected)
            actual.write_text("changed!")
            with self.assertRaises(ValueError):
                identical(actual, expected)


class ChartTests(unittest.TestCase):
    def test_gap_is_not_bridged_and_unavailable_series_labeled(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "test.svg"
            fig = Figure("Example", "Synthetic monthly values", ["Source: fixture"], panels=1)
            dates = [f"2026-0{i}-01" for i in range(1, 6)]
            fig.line(0, "Panel", dates, [
                ("Gap", [1, None, 2, 3, 4], "#123456"),
                ("Missing", [None] * 5, "#654321")], "units")
            fig.save(out)
            xml = ET.parse(out)
            ns = {"s": "http://www.w3.org/2000/svg"}
            lines = xml.findall(".//s:polyline", ns)
            self.assertEqual(len(lines), 1)
            self.assertEqual(len(lines[0].attrib["points"].split()), 3)
            self.assertIn("Unavailable", out.read_text())
            self.assertTrue(xml.findall(".//s:circle", ns))

    def test_single_zero_value_and_misaligned_lengths(self):
        fig = Figure("Example", "Synthetic", [], panels=1)
        fig.line(0, "Panel", ["2026-01-01"], [("Zero", [0], "#123456")], "units")
        with self.assertRaises(ValueError):
            fig.line(0, "Panel", ["2026-01-01"], [("Mismatch", [], "#123456")], "units")
