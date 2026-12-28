"""Regression tests for the published OpenAPI contract and frontend module assets."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from app import create_app, load_data

ROOT = Path(__file__).resolve().parents[1]
ROWS = load_data()


class ApiContractTests(unittest.TestCase):
    def test_openapi_contract_is_valid_and_covers_every_api_route(self):
        contract = json.loads((ROOT / "docs" / "openapi.json").read_text(encoding="utf-8"))
        self.assertEqual(contract["openapi"], "3.1.0")
        self.assertEqual(
            set(contract["paths"]),
            {
                "/api/health",
                "/api/provenance",
                "/api/overview",
                "/api/hotspots",
                "/api/forecast",
                "/api/analytics",
                "/api/model-evaluation",
                "/api/quality",
                "/api/resource-plan",
                "/api/export.csv",
            },
        )
        self.assertTrue(all(set(item) == {"get"} for item in contract["paths"].values()))

    def test_provenance_schema_documents_path_withholding(self):
        contract = json.loads((ROOT / "docs" / "openapi.json").read_text(encoding="utf-8"))
        schema = contract["components"]["schemas"]["Provenance"]
        self.assertIn("fingerprint", schema["required"])
        self.assertEqual(schema["properties"]["path_disclosed"]["const"], False)
        self.assertEqual(schema["properties"]["fingerprint"]["properties"]["algorithm"]["const"], "sha256")

    def test_openapi_forecast_limits_match_api_bounds(self):
        contract = json.loads((ROOT / "docs" / "openapi.json").read_text(encoding="utf-8"))
        parameters = {
            item["name"]: item["schema"]
            for item in contract["paths"]["/api/forecast"]["get"]["parameters"]
        }
        self.assertEqual((parameters["horizon"]["minimum"], parameters["horizon"]["maximum"]), (1, 6))
        self.assertEqual(parameters["method"]["enum"][0], "auto")


class FrontendModuleTests(unittest.TestCase):
    def request(self, path):
        result = {}

        def start_response(status, headers):
            result["status"] = status
            result["headers"] = dict(headers)

        app = create_app(ROWS)
        body = b"".join(app({
            "REQUEST_METHOD": "GET",
            "PATH_INFO": path,
            "QUERY_STRING": "",
        }, start_response))
        return result, body

    def test_provenance_module_is_served_as_javascript(self):
        response, body = self.request("/static/provenance.js")
        self.assertEqual(response["status"], "200 OK")
        self.assertTrue(response["headers"]["Content-Type"].startswith("text/javascript"))
        self.assertIn(b"renderDatasetProvenance", body)
        self.assertIn(b"copyDatasetFingerprint", body)

    def test_main_browser_entry_loads_provenance_before_dashboard(self):
        response, body = self.request("/")
        self.assertEqual(response["status"], "200 OK")
        provenance_tag = body.index(b'src="/static/provenance.js" defer')
        dashboard_tag = body.index(b'src="/static/app.js" defer')
        self.assertLess(provenance_tag, dashboard_tag)


if __name__ == "__main__":
    unittest.main()
