import unittest

from analytics import (
    build_advanced_forecast,
    build_analytics_summary,
    build_model_evaluation,
    build_quality_report,
)
from app import load_data

ROWS = load_data()


class AdvancedAnalyticsTests(unittest.TestCase):
    def test_model_evaluation_compares_three_baselines(self):
        result = build_model_evaluation(ROWS)
        self.assertTrue(result["available"])
        self.assertEqual(set(result["methods"]), {
            "last_observation", "trailing_3_month_mean", "trend_adjusted_mean"
        })
        self.assertEqual(result["methods"]["trend_adjusted_mean"]["evaluation_periods"], 6)

    def test_forecast_auto_selection_returns_bounded_points(self):
        result = build_advanced_forecast(ROWS, 6, "auto")
        self.assertIn(result["selected_method"], {
            "last_observation", "trailing_3_month_mean", "trend_adjusted_mean"
        })
        self.assertEqual(len(result["forecasts"]), 6)
        self.assertTrue(all(p["lower"] <= p["expected"] <= p["upper"] for p in result["forecasts"]))
        self.assertIn("not calibrated", result["disclaimer"])

    def test_forecast_accepts_explicit_method(self):
        result = build_advanced_forecast(ROWS, 2, "trailing_3_month_mean")
        self.assertEqual(result["selected_method"], "trailing_3_month_mean")
        self.assertEqual(result["forecasts"][0]["expected"], result["forecasts"][1]["expected"])

    def test_short_history_uses_variability_fallback(self):
        short_rows = [row for row in ROWS if row["month"] <= "2026-07"]
        result = build_advanced_forecast(short_rows, 2, "auto")
        self.assertFalse(result["backtest_available"])
        self.assertIn("Recent three-month", result["uncertainty_basis"])

    def test_forecast_rejects_unknown_method(self):
        with self.assertRaises(ValueError):
            build_advanced_forecast(ROWS, 2, "magic_model")

    def test_analytics_summary_includes_rolling_and_rate_metrics(self):
        result = build_analytics_summary(ROWS)
        self.assertEqual(len(result["series"]), 12)
        self.assertGreater(result["rolling_3_month_average"], 0)
        self.assertGreater(result["latest_period_rate_per_1000"], 0)
        self.assertGreaterEqual(result["top_3_zone_share_pct"], 0)

    def test_quality_report_is_explicit_about_fairness(self):
        result = build_quality_report(ROWS)
        self.assertEqual(result["status"], "healthy")
        self.assertEqual(result["coverage_pct"], 100)
        self.assertEqual(result["demographic_fairness_assessment"], "not_assessed")
        self.assertTrue(any(item["status"] == "not_assessed" for item in result["checks"]))


if __name__ == "__main__":
    unittest.main()
