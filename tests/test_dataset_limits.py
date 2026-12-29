"""Regression tests for bounded, strict aggregate dataset ingestion."""
from __future__ import annotations

import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import (
    FIELDS,
    MAX_DATASET_BYTES,
    MAX_DATASET_MONTHS,
    MAX_DATASET_ROWS,
    MAX_DATASET_ZONES,
    MAX_QUERY_STRING_LENGTH,
    DatasetError,
    create_app,
    load_data,
)

ROOT = Path(__file__).resolve().parents[1]
HEADERS = ["month", "zone_id", "zone_name", "incidents", "area_sq_km", "population_1000"]


def aggregate_csv(month_count: int = 6, zones: tuple[str, ...] = ("A",)) -> str:
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(HEADERS)
    for offset in range(month_count):
        serial = 2025 * 12 + 1 + offset
        year, month = divmod(serial, 12)
        for zone in zones:
            writer.writerow([f"{year:04d}-{month:02d}", zone, f"Zone {zone}", 3, 1.5, 2.0])
    return output.getvalue()


class DatasetLimitTests(unittest.TestCase):
    def write_dataset(self, content: str) -> Path:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "aggregate.csv"
        path.write_text(content, encoding="utf-8")
        return path

    def test_file_size_limit_is_checked_before_parsing(self):
        path = self.write_dataset(aggregate_csv())
        with patch("app.MAX_DATASET_BYTES", 10), self.assertRaisesRegex(DatasetError, "32 MiB file-size limit"):
            load_data(path)

    def test_row_limit_rejects_an_oversized_panel(self):
        path = self.write_dataset(aggregate_csv())
        with patch("app.MAX_DATASET_ROWS", 5), self.assertRaisesRegex(DatasetError, "120,000-row limit"):
            load_data(path)

    def test_zone_limit_rejects_excessive_geographic_cardinality(self):
        path = self.write_dataset(aggregate_csv(zones=("A", "B")))
        with patch("app.MAX_DATASET_ZONES", 1), self.assertRaisesRegex(DatasetError, "5,000-zone limit"):
            load_data(path)

    def test_history_limit_rejects_excessive_monthly_windows(self):
        path = self.write_dataset(aggregate_csv(month_count=6))
        with patch("app.MAX_DATASET_MONTHS", 5), self.assertRaisesRegex(DatasetError, "240-month history limit"):
            load_data(path)

    def test_incident_counts_must_use_ascii_non_negative_integer_notation(self):
        source = aggregate_csv()
        lines = source.splitlines()
        for invalid in ("+3", "-3", "3.0", "3e0", "3_0", "٣"):
            with self.subTest(invalid=invalid):
                mutated = lines.copy()
                columns = mutated[1].split(",")
                columns[3] = invalid
                mutated[1] = ",".join(columns)
                path = self.write_dataset("\n".join(mutated) + "\n")
                with self.assertRaisesRegex(DatasetError, "non-negative whole number"):
                    load_data(path)


    def test_machine_readable_contract_matches_runtime_limits(self):
        contract = json.loads(
            (ROOT / "docs" / "data_contract.schema.json").read_text(encoding="utf-8")
        )
        limits = contract["x-contract"]
        self.assertEqual(set(contract["required"]), FIELDS)
        self.assertFalse(contract["additionalProperties"])
        self.assertEqual(limits["schema_version"], "zone-month-aggregate/v1")
        self.assertEqual(limits["max_file_size_bytes"], MAX_DATASET_BYTES)
        self.assertEqual(limits["max_data_rows"], MAX_DATASET_ROWS)
        self.assertEqual(limits["max_distinct_zones"], MAX_DATASET_ZONES)
        self.assertEqual(limits["max_consecutive_months"], MAX_DATASET_MONTHS)
        self.assertEqual(MAX_QUERY_STRING_LENGTH, 2_048)

    def test_query_string_budget_returns_414(self):
        app = create_app(load_data(ROOT / "data" / "demo_aggregates.csv"))
        response = {}

        def start_response(status, headers):
            response["status"] = status
            response["headers"] = dict(headers)

        body = b"".join(app({
            "REQUEST_METHOD": "GET",
            "PATH_INFO": "/api/health",
            "QUERY_STRING": "q=" + ("x" * 2_047),
        }, start_response))
        self.assertEqual(response["status"], "414 URI Too Long")
        self.assertIn("Content-Security-Policy", response["headers"])
        self.assertIn("2,048-character limit", json.loads(body)["error"])


if __name__ == "__main__":
    unittest.main()
