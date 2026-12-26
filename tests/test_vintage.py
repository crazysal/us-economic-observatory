"""Behavioral tests for the source-agnostic contract and immutable replay."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
from tools import vintage
from tests.fixtures.build_vintages import build, write_table, write_json, OLD, NEW

SERIES = "synthetic_widget_output"


class VintageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.before = build(self.root / "before")
        self.after = build(self.root / "after", later=True)

    def edit(self, bundle, name, update):
        with (bundle / name).open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        update(rows)
        write_table(bundle, name, rows)

    def edit_json(self, bundle, name, update):
        path = bundle / name
        data = json.loads(path.read_text())
        update(data)
        write_json(path, data)

    def freeze_both(self):
        return (vintage.freeze(self.before, self.root / "snapshots"),
                vintage.freeze(self.after, self.root / "snapshots"))

    def test_fixture_replays_and_preserves_revision_attribution(self):
        before = vintage.freeze(self.before, self.root / "snapshots")
        old_manifest = (before / "manifest.json").read_bytes()
        old_observations = (before / "observations.csv").read_bytes()
        after = vintage.freeze(self.after, self.root / "snapshots")
        result = vintage.compare(before, after, SERIES, "SYNTH", OLD, NEW)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["as_published_old"]["value"], "100")
        self.assertEqual(result["restated_old"]["value"], "102")
        self.assertEqual(result["later_new"]["value"], "112")
        self.assertEqual((result["as_published_delta"], result["restated_delta"], result["revision_delta"]), ("12", "10", "2"))
        self.assertNotEqual(result["as_published_old"]["vintage"], result["restated_old"]["vintage"])
        self.assertEqual((before / "manifest.json").read_bytes(), old_manifest)
        self.assertEqual((before / "observations.csv").read_bytes(), old_observations)
        self.assertTrue(before.is_relative_to(self.root / "snapshots" / "synthetic"))
        vintage.verify(before)

    def test_after_cutoff_retrieval_is_valid_when_source_predates_cutoff(self):
        self.assertEqual(len(vintage.validate_bundle(self.before).observations), 1)

    def test_same_day_release_after_exact_cutoff_rejected(self):
        # Pacific Feb 3 23:59:59 = UTC Feb 4 07:59:59.
        self.edit(self.before, "sources.csv", lambda r: r[0].update(available_at_utc="2000-02-04T08:00:00Z"))
        with self.assertRaisesRegex(vintage.ContractError, "after cutoff"):
            vintage.validate_bundle(self.before)

    def test_malformed_observation_and_source_lineage_rejected(self):
        for field, value, message in (
            ("source_id", "missing", "missing source"),
            ("unit", "dollars", "inconsistent unit"),
            ("scale", "1000", "inconsistent scale"),
            ("period_start", "2000-01-02", "misaligned monthly"),
            ("period_type", "stock", "frequency/period type"),
            ("vintage", "future", "vintage/release/raw"),
            ("value", "NaN", "nonfinite"),
            ("status", "scenario", "status mismatch"),
        ):
            with self.subTest(field=field):
                b = build(self.root / ("case-" + field))
                self.edit(b, "observations.csv", lambda r: r[0].update({field: value}))
                with self.assertRaisesRegex(vintage.ContractError, message):
                    vintage.validate_bundle(b)

    def test_duplicate_period_selected_even_with_different_obs_id_rejected(self):
        self.edit(self.before, "observations.csv", lambda rows: rows.append({**rows[0], "observation_id": "duplicate"}))
        with self.assertRaisesRegex(vintage.ContractError, "selected observations: duplicate"):
            vintage.validate_bundle(self.before)

    def test_missing_value_is_not_zero_and_is_not_compared(self):
        self.edit(self.after, "observations.csv", lambda r: r[0].update(value="", status="unavailable", notes="missing historical revision"))
        # Missingness must have its own explicit source-status record.
        def add_missing(rows):
            missing = {**rows[0], "source_id": "missing-history", "source_status": "unavailable"}
            rows.append(missing)
        self.edit(self.after, "sources.csv", add_missing)
        self.edit(self.after, "observations.csv", lambda r: r[0].update(source_id="missing-history"))
        self.edit(self.after, "claims.csv", lambda r: r[0].update(source_ids="missing-history"))
        before, after = self.freeze_both()
        result = vintage.compare(before, after, SERIES, "SYNTH", OLD, NEW)
        self.assertEqual(result["as_published_delta"], "12")
        self.assertIsNone(result["restated_delta"])
        self.assertIsNone(result["revision_delta"])
        self.assertEqual(result["restated_old"]["value"], "")
        self.assertEqual(result["status"], "partial_or_noncomparable")

    def test_definition_change_blocks_cross_vintage_delta(self):
        self.edit(self.after, "series.csv", lambda r: r[0].update(definition_version="2", concept="Changed concept"))
        self.edit(self.after, "observations.csv", lambda r: [x.update(definition_version="2") for x in r])
        self.edit_json(self.after, "preflight.json", lambda x: x["series"][0].update(definition_version="2"))
        before, after = self.freeze_both()
        result = vintage.compare(before, after, SERIES, "SYNTH", OLD, NEW)
        self.assertIsNone(result["as_published_delta"])
        self.assertIsNone(result["revision_delta"])
        self.assertEqual(result["restated_delta"], "10")

    def test_freeze_refuses_overwrite_and_verifier_detects_tampering(self):
        frozen = vintage.freeze(self.before, self.root / "snapshots")
        original = (frozen / "manifest.json").read_bytes()
        with self.assertRaisesRegex(vintage.ContractError, "never overwrite"):
            vintage.freeze(self.before, self.root / "snapshots")
        self.assertEqual((frozen / "manifest.json").read_bytes(), original)
        self.edit(frozen, "observations.csv", lambda r: r[0].update(value="777"))
        with self.assertRaisesRegex(vintage.ContractError, "manifest checksum"):
            vintage.verify(frozen)

    def test_raw_hash_mismatch_and_unlisted_files_block_freeze(self):
        (self.before / "raw" / "widget-release.json").write_text("modified")
        with self.assertRaisesRegex(vintage.ContractError, "raw asset or hash mismatch"):
            vintage.freeze(self.before, self.root / "snapshots")
        (self.after / "unreviewed.csv").write_text("unexpected")
        with self.assertRaisesRegex(vintage.ContractError, "unexpected or missing bundle files"):
            vintage.freeze(self.after, self.root / "snapshots")

    def test_real_hold_and_discovery_only_rows_cannot_be_frozen(self):
        self.edit_json(self.before, "run.json", lambda x: x.update(run_kind="inaugural"))
        with self.assertRaisesRegex(vintage.ContractError, "real bundle blocked"):
            vintage.validate_bundle(self.before)
        self.edit(self.after, "series.csv", lambda r: r[0].update(definition_version="1-proposed"))
        self.edit_json(self.after, "preflight.json", lambda x: x["series"][0].update(definition_version="1-proposed"))
        with self.assertRaisesRegex(vintage.ContractError, "discovery row"):
            vintage.validate_bundle(self.after)

    def test_claim_and_transform_dangling_references_rejected(self):
        self.edit(self.before, "claims.csv", lambda r: r[0].update(source_ids="unknown"))
        with self.assertRaisesRegex(vintage.ContractError, "broken claim lineage"):
            vintage.validate_bundle(self.before)
        write_table(self.after, "transforms.csv", [{
            "transform_id": "bad", "method": "example", "version": "1",
            "code_ref": "fixture", "parent_observation_ids": "missing", "parameters_json": "{}",
        }])
        with self.assertRaisesRegex(vintage.ContractError, "missing parent"):
            vintage.validate_bundle(self.after)

    def test_rolling_window_uses_complete_periods_and_traceable_parents(self):
        complete = build(self.root / "complete", later=True, complete=True)
        frozen = vintage.freeze(complete, self.root / "complete-snapshots")
        result = vintage.complete_window(frozen, SERIES, "SYNTH", OLD[0], NEW[1])
        self.assertEqual(result["value"], "320")
        self.assertEqual(len(result["parent_observation_ids"]), 3)
        self.assertEqual(result["status"], "derived")
        incomplete = vintage.freeze(self.after, self.root / "incomplete-snapshots")
        with self.assertRaisesRegex(vintage.ContractError, "lacks measured period 2000-02-01"):
            vintage.complete_window(incomplete, SERIES, "SYNTH", OLD[0], NEW[1])

    def test_window_respects_measurement_type(self):
        for rule, kind, adjustment, expected in (
            ("mean_saar", "flow_rate", "SAAR", "104"),
            ("end_period", "stock", "NSA", "112"),
            ("sum_nsa", "stock", "NSA", None),
        ):
            with self.subTest(rule=rule, kind=kind):
                b = build(self.root / (rule + kind), later=True, complete=True)
                self.edit(b, "series.csv", lambda r: r[0].update(aggregation_rule=rule, period_type=kind, seasonal_adjustment=adjustment))
                self.edit(b, "sources.csv", lambda r: r[0].update(seasonal_adjustment=adjustment))
                self.edit(b, "observations.csv", lambda r: [x.update(period_type=kind, seasonal_adjustment=adjustment) for x in r])
                frozen = vintage.freeze(b, self.root / ("snapshots-" + rule + kind))
                if expected is None:
                    with self.assertRaisesRegex(vintage.ContractError, "not a supported safe rule"):
                        vintage.complete_window(frozen, SERIES, "SYNTH", OLD[0], NEW[1])
                else:
                    result = vintage.complete_window(frozen, SERIES, "SYNTH", OLD[0], "2000-02-29" if rule == "mean_saar" else NEW[1])
                    self.assertEqual(result["value"], expected)

    def test_transform_cycle_rejected(self):
        self.edit(self.after, "observations.csv", lambda r: r[0].update(status="derived", transform_id="cycle"))
        with (self.after / "observations.csv").open(newline="", encoding="utf-8") as stream:
            first = next(csv.DictReader(stream))
        write_table(self.after, "transforms.csv", [{
            "transform_id": "cycle", "method": "example", "version": "1", "code_ref": "fixture",
            "parent_observation_ids": first["observation_id"], "parameters_json": "{}",
        }])
        with self.assertRaisesRegex(vintage.ContractError, "cyclic transform"):
            vintage.validate_bundle(self.after)

    def test_templates_match_versioned_contract(self):
        root = Path(__file__).resolve().parents[1]
        files = {"series.csv": "config/series_template.csv", "sources.csv": "data/sources_template.csv",
                 "observations.csv": "data/observations_template.csv", "transforms.csv": "data/transforms_template.csv",
                 "claims.csv": "research/claims_template.csv"}
        for name, path in files.items():
            self.assertEqual((root / path).read_text().strip(), vintage.SCHEMAS[name])


if __name__ == "__main__":
    unittest.main()
