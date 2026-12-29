"""Static semantic accessibility audit for the dashboard HTML."""
from __future__ import annotations

import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PAGE = ROOT / "static" / "index.html"


class DashboardAccessibilityParser(HTMLParser):
    """Collect structural and accessible-name signals without executing page scripts."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.language = ""
        self.title_parts: list[str] = []
        self.in_title = False
        self.main_count = 0
        self.main_ids: set[str] = set()
        self.heading_count = 0
        self.skip_link_found = False
        self.navigation: list[dict[str, str]] = []
        self.controls: list[dict[str, str]] = []
        self.label_targets: set[str] = set()
        self.nested_label_controls: set[str] = set()
        self.label_depth = 0
        self.buttons: list[dict[str, object]] = []
        self.active_buttons: list[dict[str, object]] = []
        self.images: list[dict[str, str]] = []
        self.graphics: list[dict[str, str]] = []
        self.ids: list[str] = []
        self.table_count = 0
        self.tables_with_headers = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        element_id = values.get("id", "")
        if element_id:
            self.ids.append(element_id)

        if tag == "html":
            self.language = values.get("lang", "").strip()
        elif tag == "title":
            self.in_title = True
        elif tag == "main":
            self.main_count += 1
            if element_id:
                self.main_ids.add(element_id)
        elif tag == "h1":
            self.heading_count += 1
        elif tag == "nav":
            self.navigation.append(values)
        elif tag == "a":
            classes = set(values.get("class", "").split())
            if values.get("href") == "#main" and "skip" in classes:
                self.skip_link_found = True
        elif tag == "label":
            target = values.get("for", "").strip()
            if target:
                self.label_targets.add(target)
            self.label_depth += 1
        elif tag in {"input", "select", "textarea"}:
            if tag == "input" and values.get("type", "").lower() == "hidden":
                return
            self.controls.append(values)
            if self.label_depth:
                if element_id:
                    self.nested_label_controls.add(element_id)
        elif tag == "button":
            record: dict[str, object] = {"attrs": values, "text": []}
            self.buttons.append(record)
            self.active_buttons.append(record)
        elif tag == "img":
            self.images.append(values)
        elif tag == "svg":
            self.graphics.append(values)
        elif tag == "table":
            self.table_count += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag == "label":
            self.label_depth = max(0, self.label_depth - 1)
        elif tag == "button" and self.active_buttons:
            self.active_buttons.pop()

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        for button in self.active_buttons:
            text_parts = button["text"]
            if isinstance(text_parts, list):
                text_parts.append(data)

    def audit(self) -> list[str]:
        issues: list[str] = []
        if not self.language:
            issues.append("The root html element must declare a document language.")
        if not "".join(self.title_parts).strip():
            issues.append("The document must have a non-empty title.")
        if self.main_count != 1 or "main" not in self.main_ids:
            issues.append("The page must expose exactly one main landmark with id='main'.")
        if not self.skip_link_found:
            issues.append("A visible skip link targeting #main is required.")
        if self.heading_count < 1:
            issues.append("The page must contain a primary h1 heading.")
        for navigation in self.navigation:
            if not (navigation.get("aria-label") or navigation.get("aria-labelledby")):
                issues.append("Every navigation landmark must have an accessible name.")
                break
        for control in self.controls:
            control_id = control.get("id", "")
            named = any(
                control.get(attribute, "").strip()
                for attribute in ("aria-label", "aria-labelledby", "title")
            )
            associated = bool(control_id) and (
                control_id in self.label_targets or control_id in self.nested_label_controls
            )
            if not named and not associated:
                issues.append(
                    f"Form control {control_id or '(without id)'} must have an associated label or accessible name."
                )
        for button in self.buttons:
            attributes = button["attrs"]
            text_parts = button["text"]
            label_text = "".join(text_parts).strip() if isinstance(text_parts, list) else ""
            named = any(
                attributes.get(attribute, "").strip()
                for attribute in ("aria-label", "aria-labelledby", "title")
            ) or bool(label_text)
            if not named:
                issues.append("Every button must have an accessible name.")
                break
        for image in self.images:
            if "alt" not in image:
                issues.append("Every image must declare an alt attribute (empty for decorative images).")
                break
        for graphic in self.graphics:
            named = bool(graphic.get("aria-label") or graphic.get("aria-labelledby"))
            if graphic.get("role") == "img" and not named:
                issues.append("Every SVG with role='img' must have an accessible name.")
                break
        duplicates = sorted(value for value, count in Counter(self.ids).items() if count > 1)
        if duplicates:
            issues.append("Duplicate element IDs: " + ", ".join(duplicates))
        return issues


def audit_html(source: str) -> list[str]:
    """Return structural accessibility issues for an HTML document."""
    parser = DashboardAccessibilityParser()
    parser.feed(source)
    parser.close()
    return parser.audit()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", nargs="?", type=Path, default=DEFAULT_PAGE)
    args = parser.parse_args(argv)
    try:
        source = args.page.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        print("Accessibility audit could not read the selected HTML document.")
        return 2

    issues = audit_html(source)
    if issues:
        print("Static accessibility audit: failed")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print("Static accessibility audit: passed")
    print("Checked: language, title, main landmark, skip link, headings, labels, button names, chart names, image alt attributes, and ID uniqueness.")
    print("Manual keyboard, contrast, zoom, browser, and assistive-technology checks remain required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
