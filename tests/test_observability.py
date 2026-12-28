"""Tests for safe request IDs, timing headers, and structured access events."""
from __future__ import annotations

import json
import logging
import unittest

from app import create_app, load_data

ROWS = load_data()


class RequestTelemetryTests(unittest.TestCase):
    def request(self, path: str, query: str = "", method: str = "GET"):
        app = create_app(ROWS)
        result: dict = {}

        def start_response(status, headers):
            result["status"] = status
            result["headers"] = dict(headers)

        environ = {
            "REQUEST_METHOD": method,
            "PATH_INFO": path,
            "QUERY_STRING": query,
        }
        body = b"".join(app(environ, start_response))
        return result, body

    def test_response_includes_generated_request_id_and_timing(self):
        response, _ = self.request("/api/health")
        request_id = response["headers"]["X-Request-ID"]
        self.assertRegex(request_id, r"^[0-9a-f]{32}$")
        self.assertRegex(response["headers"]["Server-Timing"], r"^app;dur=\d+\.\d{2}$")

    def test_access_event_omits_query_string(self):
        app = create_app(ROWS)
        result: dict = {}

        def start_response(status, headers):
            result["status"] = status
            result["headers"] = dict(headers)

        secret = "sensitive-query-value"
        environ = {
            "REQUEST_METHOD": "GET",
            "PATH_INFO": "/api/health",
            "QUERY_STRING": f"token={secret}",
        }
        logger = logging.getLogger("crime_intelligence.access")
        with self.assertLogs(logger, level="INFO") as captured:
            b"".join(app(environ, start_response))

        event = json.loads(captured.records[0].getMessage())
        self.assertEqual(event["event"], "http_request")
        self.assertEqual(event["route"], "/api/health")
        self.assertEqual(event["status_code"], 200)
        self.assertNotIn(secret, captured.records[0].getMessage())
        self.assertEqual(environ["crime_intelligence.request_id"], result["headers"]["X-Request-ID"])

    def test_unknown_paths_use_a_low_cardinality_route_label(self):
        app = create_app(ROWS)
        result: dict = {}

        def start_response(status, headers):
            result["status"] = status

        environ = {
            "REQUEST_METHOD": "GET",
            "PATH_INFO": "/account/private-reference",
            "QUERY_STRING": "",
        }
        logger = logging.getLogger("crime_intelligence.access")
        with self.assertLogs(logger, level="INFO") as captured:
            b"".join(app(environ, start_response))

        event = json.loads(captured.records[0].getMessage())
        self.assertEqual(result["status"], "404 Not Found")
        self.assertEqual(event["route"], "/other")
        self.assertNotIn("private-reference", captured.records[0].getMessage())


if __name__ == "__main__":
    unittest.main()
