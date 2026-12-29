"""Tests for the deterministic API benchmark harness."""
from __future__ import annotations

import unittest

from scripts.benchmark_api import percentile, run_benchmarks


class ApiBenchmarkTests(unittest.TestCase):
    def test_percentile_interpolates_between_observations(self):
        self.assertEqual(percentile([10.0, 20.0, 30.0, 40.0], 0.95), 38.5)

    def test_percentile_rejects_empty_samples_and_invalid_fraction(self):
        with self.assertRaises(ValueError):
            percentile([], 0.95)
        with self.assertRaises(ValueError):
            percentile([1.0], 1.1)

    def test_benchmark_exercises_every_read_only_route(self):
        report = run_benchmarks(iterations=2, warmup=1, max_p95_ms=10_000)
        self.assertTrue(report["passed"])
        self.assertEqual(report["total_measured_requests"], 2 * 10)
        self.assertEqual(
            set(report["routes"]),
            {
                "health",
                "overview",
                "hotspots",
                "analytics",
                "model_evaluation",
                "quality",
                "provenance",
                "forecast",
                "resource_plan",
                "csv_export",
            },
        )
        self.assertTrue(all(route["response_bytes"] > 0 for route in report["routes"].values()))
        self.assertTrue(all(route["p95_ms"] >= 0 for route in report["routes"].values()))

    def test_benchmark_rejects_invalid_budgets(self):
        for kwargs in (
            {"iterations": 0},
            {"iterations": True},
            {"warmup": -1},
            {"warmup": 101},
            {"max_p95_ms": 0},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                run_benchmarks(**kwargs)


if __name__ == "__main__":
    unittest.main()
