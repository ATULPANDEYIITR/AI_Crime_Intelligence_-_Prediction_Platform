import json
import tempfile
import unittest
from pathlib import Path

from app import (
    DatasetError,
    InputError,
    build_csv_export,
    build_forecast,
    build_hotspots,
    build_resource_plan,
    create_app,
    load_data,
)

ROOT = Path(__file__).resolve().parents[1]
ROWS = load_data(ROOT / "data" / "demo_aggregates.csv")


class AnalyticsTests(unittest.TestCase):
    def test_dataset_is_complete(self):
        self.assertEqual(len(ROWS), 84)
        self.assertEqual(len({r["zone_id"] for r in ROWS}), 7)
        self.assertEqual(len({r["month"] for r in ROWS}), 12)

    def test_hotspots_are_sorted_and_bounded(self):
        zones = build_hotspots(ROWS)
        scores = [z["risk_index"] for z in zones]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertTrue(all(0 <= score <= 100 for score in scores))

    def test_forecast_bounds_and_horizon(self):
        result = build_forecast(ROWS, 6)
        self.assertEqual(len(result["forecasts"]), 6)
        self.assertTrue(all(p["lower"] <= p["expected"] <= p["upper"] for p in result["forecasts"]))

    def test_forecast_rejects_invalid_horizon(self):
        for value in (0, 7, True, 1.5):
            with self.subTest(value=value), self.assertRaises(InputError):
                build_forecast(ROWS, value)

    def test_resource_plan_sums_to_requested_units(self):
        result = build_resource_plan(ROWS, 37)
        self.assertEqual(sum(x["units"] for x in result["allocations"]), 37)

    def test_resource_plan_rejects_invalid_units(self):
        for value in (0, 501, True, 2.5):
            with self.subTest(value=value), self.assertRaises(InputError):
                build_resource_plan(ROWS, value)

    def test_unexpected_data_columns_are_rejected(self):
        bad = chr(10).join([
            "month,zone_id,zone_name,incidents,area_sq_km,population_1000,person_name",
            "2026-01,A,Alpha,1,2,3,Example",
        ]) + chr(10)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text(bad, encoding="utf-8")
            with self.assertRaises(DatasetError):
                load_data(path)

    def test_duplicate_csv_headers_are_rejected(self):
        content = chr(10).join([
            "month,zone_id,zone_name,incidents,area_sq_km,population_1000,zone_name",
            "2026-01,A,Alpha,1,2,3,Duplicate",
        ]) + chr(10)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "duplicate-headers.csv"
            path.write_text(content, encoding="utf-8")
            with self.assertRaises(DatasetError):
                load_data(path)

    def test_invalid_calendar_month_is_rejected(self):
        content = chr(10).join([
            "month,zone_id,zone_name,incidents,area_sq_km,population_1000",
            "0000-01,A,Alpha,1,2,3",
        ]) + chr(10)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid-month.csv"
            path.write_text(content, encoding="utf-8")
            with self.assertRaises(DatasetError):
                load_data(path)

    def test_month_gaps_are_rejected(self):
        source = (ROOT / "data" / "demo_aggregates.csv").read_text(encoding="utf-8")
        lines = source.splitlines()
        without_april = [lines[0], *(line for line in lines[1:] if not line.startswith("2026-04,"))]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "gap.csv"
            path.write_text(chr(10).join(without_april) + chr(10), encoding="utf-8")
            with self.assertRaises(DatasetError):
                load_data(path)

    def test_csv_export_neutralizes_formula_prefixes(self):
        records = [dict(row) for row in ROWS]
        for row in records:
            if row["zone_id"] == "CEN":
                row["zone_name"] = "=HYPERLINK(\"https://invalid.example\")"
        export = build_csv_export(records, "zones")
        self.assertIn("'=HYPERLINK", export)


class ApiTests(unittest.TestCase):
    def request(self, path="/api/health", method="GET", query=""):
        app = create_app(ROWS)
        result = {}

        def start_response(status, headers):
            result["status"] = status
            result["headers"] = dict(headers)

        env = {"REQUEST_METHOD": method, "PATH_INFO": path, "QUERY_STRING": query}
        body = b"".join(app(env, start_response))
        return result, body

    def test_health_and_security_headers(self):
        response, body = self.request()
        self.assertEqual(response["status"], "200 OK")
        self.assertEqual(json.loads(body)["status"], "ok")
        self.assertIn("Content-Security-Policy", response["headers"])

    def test_invalid_forecast_query_returns_400(self):
        response, body = self.request("/api/forecast", query="horizon=9")
        self.assertEqual(response["status"], "400 Bad Request")
        self.assertIn("horizon", json.loads(body)["error"])

    def test_mutating_method_is_rejected(self):
        response, _ = self.request("/api/health", method="POST")
        self.assertEqual(response["status"], "405 Method Not Allowed")

    def test_dashboard_is_served(self):
        response, body = self.request("/")
        self.assertEqual(response["status"], "200 OK")
        self.assertIn(b"AI Crime Intelligence", body)

    def test_advanced_analytics_and_quality_routes(self):
        for path in ("/api/analytics", "/api/model-evaluation", "/api/quality"):
            with self.subTest(path=path):
                response, body = self.request(path)
                self.assertEqual(response["status"], "200 OK")
                self.assertIsInstance(json.loads(body), dict)

    def test_provenance_route_returns_schema_and_path_withholding(self):
        response, body = self.request("/api/provenance")
        self.assertEqual(response["status"], "200 OK")
        payload = json.loads(body)
        self.assertEqual(payload["schema_version"], "zone-month-aggregate/v1")
        self.assertFalse(payload["path_disclosed"])
        self.assertRegex(payload["fingerprint"]["value"], r"^[0-9a-f]{64}$")

    def test_forecast_rejects_repeated_or_unknown_model(self):
        for query in ("method=auto&method=trailing_3_month_mean", "method=opaque"):
            with self.subTest(query=query):
                response, _ = self.request("/api/forecast", query=query)
                self.assertEqual(response["status"], "400 Bad Request")

    def test_csv_export_has_download_headers(self):
        response, body = self.request("/api/export.csv", query="report=zones")
        self.assertEqual(response["status"], "200 OK")
        self.assertTrue(response["headers"]["Content-Type"].startswith("text/csv"))
        self.assertIn("attachment;", response["headers"]["Content-Disposition"])
        self.assertIn(b"zone_id,zone_name", body)


if __name__ == "__main__":
    unittest.main()
