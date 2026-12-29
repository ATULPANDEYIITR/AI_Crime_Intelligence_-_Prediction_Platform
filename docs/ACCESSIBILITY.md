# Accessibility verification

## Automated structural audit

Run:

```sh
python -m scripts.audit_accessibility
```

The audit checks document language and title, a named main landmark, skip navigation, primary headings, named navigation landmarks, labels for form controls, accessible names for buttons, text alternatives for images and chart SVGs, and unique element IDs.

The same audit runs in GitHub Actions and is covered by unit tests. It uses Python's standard-library HTML parser and does not execute JavaScript or require a browser.

## Required manual verification

The static audit is not a WCAG conformance assessment. Before a release, manually verify:

- Complete keyboard-only navigation, logical focus order, visible focus, and no keyboard traps.
- Browser zoom and text resizing at 200% and 400% without loss of content or function.
- Text, controls, chart marks, and focus-indicator contrast.
- Screen-reader output for navigation, data tables, dynamic updates, alerts, and charts.
- Reduced-motion behavior and usability at narrow viewport widths.
- Accessible alternatives for chart values and any information conveyed by color alone.

Automated structural checks cannot establish usability, conformance, or accessibility for every assistive technology.
