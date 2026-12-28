"""Behavior tests for canonical reconciliation and missingness, not source audits."""
import unittest
from decimal import Decimal
from build import SEMANTIC, arithmetic, dates, measured, reconcile, series_key


class IntegrationBehavior(unittest.TestCase):
    def row(self,value="1",status="observed",vintage="2026-12-15",release_date="2026-12-15"):
        return dict(value=value,status=status,vintage=vintage,release_date=release_date)

    def test_same_value_different_vintage_is_not_identical_vintage(self):
        val,status,agreement=reconcile([self.row("1.0"),self.row("1",vintage="2026-12-20")])
        self.assertEqual(Decimal(val),Decimal("1"))
        self.assertEqual(status,"observed")
        self.assertEqual(agreement,"equal_value_distinct_vintage_labels")

    def test_conflicting_observations_are_not_silently_selected(self):
        for other in (self.row("2"),self.row(status="preliminary"),self.row("",status="unavailable")):
            self.assertEqual(reconcile([self.row(),other]),("","conflict","value_or_status_conflict"))

    def test_semantic_keys_do_not_merge_different_units_or_geographic_scopes(self):
        data={k:"example" for k in SEMANTIC}
        data.update(series_id="example",definition_version="1")
        for key in ("unit","scale","price_basis","seasonal_adjustment","geography_scope","period_type"):
            self.assertNotEqual(series_key(data),series_key(dict(data,**{key:"different"})))
        self.assertEqual(series_key(data),series_key(dict(data,aggregation_rule="ancillary note")))

    def test_unavailable_or_scenario_cannot_enter_measured_calculation(self):
        self.assertTrue(measured([self.row(),self.row(status="preliminary")]))
        self.assertFalse(measured([self.row(),None]))
        self.assertFalse(measured([self.row(status="scenario")]))
        self.assertFalse(measured([self.row("",status="unavailable")]))
        self.assertTrue(measured([self.row("0")]))

    def test_fiscal_and_academic_anchor_differ(self):
        self.assertEqual(dates(2026,"FY"),("2025-10-01","2026-09-30"))
        self.assertEqual(dates(2026,"AY"),("2025-07-01","2026-06-30"))
        self.assertEqual(dates(2026,"JAN-OCT"),("2026-01-01","2026-10-31"))

    def test_mortgage_zero_interest_limit_has_no_divide_by_zero(self):
        a=arithmetic("mortgage",[Decimal(0)],Decimal(1))
        b=arithmetic("mortgage",[Decimal("6")],Decimal(1))
        self.assertAlmostEqual(float(a),320000/360,places=6)
        self.assertGreater(b,a)


if __name__=="__main__":
    unittest.main()
