"""End-to-end tests for the aggregate dataset validation command."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DatasetValidationCliTests(unittest.TestCase):
    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "scripts.validate_dataset", *arguments],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=15,
        )

    def test_bundled_dataset_returns_json_provenance(self):
        result = self.run_cli("--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "valid")
        self.assertEqual(report["dataset"]["observation_count"], 84)
        self.assertEqual(report["dataset"]["zone_count"], 7)
        self.assertEqual(report["dataset"]["schema_version"], "zone-month-aggregate/v1")
        self.assertFalse(report["dataset"]["path_disclosed"])

    def test_invalid_schema_returns_nonzero_json_without_source_path(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "private" / "invalid.csv"
            source.parent.mkdir()
            source.write_text("month,zone_id,person_name\n2026-01,A,Example\n", encoding="utf-8")
            result = self.run_cli(str(source), "--json")

        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "invalid")
        self.assertIn("approved aggregate schema", report["error"])
        self.assertNotIn(str(source.parent), result.stdout)

    def test_invalid_dataset_is_actionable_in_text_mode(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "empty.csv"
            source.write_text("", encoding="utf-8")
            result = self.run_cli(str(source))

        self.assertEqual(result.returncode, 2)
        self.assertIn("Dataset invalid:", result.stdout)


if __name__ == "__main__":
    unittest.main()
