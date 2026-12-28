"""Tests for reproducible aggregate dataset fingerprints."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from app import create_app, load_data
from provenance import APPROVED_FIELDS, build_dataset_provenance

ROWS = load_data()


class DatasetProvenanceTests(unittest.TestCase):
    def test_fingerprint_matches_source_bytes(self):
        source = Path(__file__).resolve().parents[1] / "data" / "demo_aggregates.csv"
        result = build_dataset_provenance(source, ROWS)
        expected = hashlib.sha256(source.read_bytes()).hexdigest()
        self.assertEqual(result["fingerprint"], {"algorithm": "sha256", "value": expected})
        self.assertEqual(result["dataset_class"], "synthetic_demo")
        self.assertEqual(result["observation_count"], len(ROWS))
        self.assertEqual(result["zone_count"], 7)
        self.assertEqual(result["period"]["count"], 12)

    def test_external_source_path_is_not_disclosed(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "private-folder" / "aggregate.csv"
            source.parent.mkdir()
            source.write_text("synthetic test bytes", encoding="utf-8")
            result = build_dataset_provenance(source, ROWS)
        self.assertEqual(result["dataset_class"], "configured_aggregate_csv")
        self.assertFalse(result["path_disclosed"])
        self.assertNotIn(str(source.parent), str(result))
        self.assertEqual(result["approved_fields"], list(APPROVED_FIELDS))

    def test_provenance_endpoint_is_read_only_and_available(self):
        app = create_app(ROWS)
        result: dict = {}

        def start_response(status, headers):
            result["status"] = status

        body = b"".join(app({
            "REQUEST_METHOD": "GET",
            "PATH_INFO": "/api/provenance",
            "QUERY_STRING": "",
        }, start_response))
        self.assertEqual(result["status"], "200 OK")
        self.assertEqual(
            __import__("json").loads(body)["schema_version"],
            "zone-month-aggregate/v1",
        )


if __name__ == "__main__":
    unittest.main()
