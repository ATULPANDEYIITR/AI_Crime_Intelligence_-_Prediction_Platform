"""Regression tests for static dashboard accessibility checks."""
from __future__ import annotations

import unittest
from pathlib import Path

from scripts.audit_accessibility import audit_html

ROOT = Path(__file__).resolve().parents[1]


class AccessibilityAuditTests(unittest.TestCase):
    def test_current_dashboard_passes_structural_accessibility_audit(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(audit_html(page), [])

    def test_valid_minimal_page_passes(self):
        page = (
            '<html lang="en"><head><title>Accessible page</title></head><body>'
            '<a class="skip" href="#main">Skip to content</a>'
            '<nav aria-label="Primary navigation"></nav>'
            '<main id="main"><h1>Dashboard</h1>'
            '<label for="search">Search</label><input id="search">'
            '<button>Refresh</button><svg role="img" aria-label="Trend chart"></svg>'
            '</main></body></html>'
        )
        self.assertEqual(audit_html(page), [])

    def test_missing_semantics_and_unnamed_controls_are_reported(self):
        issues = audit_html("<html><body><nav></nav><main><button></button><input></main></body></html>")
        joined = " ".join(issues)
        self.assertIn("document language", joined)
        self.assertIn("non-empty title", joined)
        self.assertIn("skip link", joined)
        self.assertIn("main landmark", joined)
        self.assertIn("accessible name", joined)
        self.assertIn("associated label", joined)


if __name__ == "__main__":
    unittest.main()
