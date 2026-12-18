import copy
import json
from pathlib import Path
import tempfile
import unittest

from unitree_roi_calc import DEFAULT_DEMO_ROI, evaluate_rent_vs_buy
from unitree_roi_calc.cli import main as cli_main


def _quoted_scenario() -> dict:
    cfg = copy.deepcopy(DEFAULT_DEMO_ROI)
    cfg["pricing_mode"] = "user_quote"
    cfg["rental_day_rate_usd"] = 500.0
    cfg["new_capex_per_unit_usd"] = 20000.0
    cfg["preowned_48pt_capex_per_unit_usd"] = 14000.0
    cfg["annual_maint_new_per_unit_usd"] = 500.0
    cfg["annual_maint_used_per_unit_usd"] = 1000.0
    return cfg


class TestRentVsBuyRoiCalc(unittest.TestCase):
    def test_01_demo_custom_quote_only_warns_without_fake_msrp(self) -> None:
        report = evaluate_rent_vs_buy(copy.deepcopy(DEFAULT_DEMO_ROI))
        self.assertEqual(report.status, "WARN")
        self.assertEqual(report.recommended_option, "CUSTOM_QUOTE_REQUIRED")
        self.assertIsNone(report.breakeven_days_per_year_new_vs_rent)
        self.assertEqual([f.code for f in report.findings], ["CUSTOM_QUOTE_ONLY_ROI_INPUTS"])

    def test_02_user_quoted_g1_preowned_wins_at_45_days_and_passes_clean(self) -> None:
        cfg = _quoted_scenario()
        report = evaluate_rent_vs_buy(cfg)
        self.assertEqual(report.status, "PASS")
        self.assertEqual(report.findings, [])
        self.assertEqual(report.recommended_option, "PREOWNED_48PT")
        self.assertEqual(report.preowned_capex_savings_pct, 30.0)
        self.assertGreater(
            report.breakeven_days_per_year_new_vs_rent,
            report.breakeven_days_per_year_preowned_vs_rent,
        )

    def test_03_low_utilization_recommends_rent_over_capex(self) -> None:
        cfg = _quoted_scenario()
        cfg["annual_active_days_per_unit"] = 5
        report = evaluate_rent_vs_buy(cfg)
        self.assertEqual(report.status, "PASS")
        self.assertEqual(report.recommended_option, "RENT")

    def test_04_sensitivity_curve_switches_from_rent_to_preowned_with_days(self) -> None:
        cfg = _quoted_scenario()
        cfg["sensitivity_days_list"] = [4, 60]
        report = evaluate_rent_vs_buy(cfg)
        self.assertEqual(report.sensitivity[0].lowest_cost_option, "RENT")
        self.assertEqual(report.sensitivity[1].lowest_cost_option, "PREOWNED_48PT")

    def test_05_h2_and_h2_x_blocked_from_stage_dance_events(self) -> None:
        for plat in ("h2", "h2_x", "h1_2"):
            cfg = _quoted_scenario()
            cfg["platform"] = plat
            cfg["intended_use"] = "stage_choreography"
            report = evaluate_rent_vs_buy(cfg)
            self.assertEqual(report.status, "REJECT")
            self.assertIn("H2_NO_STAGE_DANCE", {f.code for f in report.findings})

    def test_06_standard_b2_ip67_blocked_in_atex_hazardous_zone(self) -> None:
        cfg = _quoted_scenario()
        cfg["platform"] = "b2_ip67"
        cfg["intended_use"] = "outdoor_patrol"
        cfg["zone_class"] = "zone_1"
        r1 = evaluate_rent_vs_buy(cfg)
        self.assertEqual(r1.status, "REJECT")
        self.assertIn("NON_EX_IP67_IN_HAZARDOUS_ZONE", {f.code for f in r1.findings})

        cfg["platform"] = "b2_ex"
        r2 = evaluate_rent_vs_buy(cfg)
        self.assertEqual(r2.status, "PASS")

    def test_07_unverified_preowned_without_48pt_rejected(self) -> None:
        cfg = _quoted_scenario()
        cfg["preowned_48pt_inspected"] = False
        report = evaluate_rent_vs_buy(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("UNVERIFIED_PREOWNED_WITHOUT_48PT", {f.code for f in report.findings})

    def test_08_user_quote_missing_rate_raises_value_error(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_ROI)
        cfg["pricing_mode"] = "user_quote"
        with self.assertRaises(ValueError):
            evaluate_rent_vs_buy(cfg)

    def test_09_equal_total_cost_prefers_rent_then_preowned_deterministic(self) -> None:
        cfg = _quoted_scenario()
        cfg["sensitivity_days_list"] = [15, 30, 90]
        report = evaluate_rent_vs_buy(cfg)
        self.assertEqual(len(report.sensitivity), 3)

    def test_10_h2_research_display_allowed_when_not_stage_dance(self) -> None:
        cfg = _quoted_scenario()
        cfg["platform"] = "h2"
        cfg["intended_use"] = "lab_research_static_exhibit"
        report = evaluate_rent_vs_buy(cfg)
        self.assertEqual(report.status, "PASS")

    def test_11_nan_rate_or_bad_days_fails_closed(self) -> None:
        cfg = _quoted_scenario()
        cfg["rental_day_rate_usd"] = float("nan")
        with self.assertRaises(ValueError):
            evaluate_rent_vs_buy(cfg)

        cfg2 = _quoted_scenario()
        cfg2["annual_active_days_per_unit"] = 400
        with self.assertRaises(ValueError):
            evaluate_rent_vs_buy(cfg2)

    def test_12_cli_demo_audit_strict_and_json(self) -> None:
        self.assertEqual(cli_main(["demo", "--json"]), 0)
        self.assertEqual(cli_main(["demo", "--strict"]), 1)
        cfg = _quoted_scenario()
        cfg["platform"] = "h2"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "h2_reject.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            self.assertEqual(cli_main(["audit", str(p)]), 1)


if __name__ == "__main__":
    unittest.main()
