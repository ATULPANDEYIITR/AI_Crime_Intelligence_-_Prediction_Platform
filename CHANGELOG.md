# Changelog

## Unreleased — Advanced analytics workbench

### Experience and usability
- Added persistent light/dark themes, responsive slide-in mobile navigation, keyboard shortcut to zone search, and accessible feedback toasts.
- Added interactive 3/6/12-month chart windows and area/line/bar visualization modes.
- Added a rule-based Insight Studio with deterministic aggregate summaries and downloadable briefing report.

### Reliability and quality
- Added a static accessibility audit for semantic landmarks, labels, accessible names, chart descriptions, alt attributes, and duplicate IDs.
- Added explicit file-size, row-count, zone-count, history-length, and query-string budgets for aggregate data processing.
- Added a versioned machine-readable aggregate CSV contract and regression tests for boundary and malformed-input cases.
- Added an in-process benchmark for ten read-only API routes and a CI p95 smoke budget.

### Current development
- Separated dataset provenance rendering and clipboard interactions into a small, namespaced browser script so static analysis can inspect the feature without introducing a frontend build system.
- Added API contract tests for OpenAPI coverage, forecast bounds, provenance schema, and frontend asset delivery.


### Added
- Expanding-window one-month-ahead evaluation for three transparent forecast baselines.
- MAE, RMSE, WAPE and signed-bias reporting with automatic WAPE-based baseline selection.
- Historical-error-based planning ranges, clearly distinguished from calibrated prediction intervals.
- Rolling three- and six-month analytics, population-normalized rates, and top-three concentration.
- Data-quality dashboard with completeness, monthly continuity, denominator and fairness status.
- Monthly, zone-summary, and forecast CSV exports with spreadsheet-formula injection mitigation.
- Regression tests for evaluation, export, data continuity and advanced API routes.

### Improved
- Data loading now rejects gaps in monthly periods.
- CI workflow actions updated to current Node 24-compatible major versions.
- Python test imports corrected after the first remote Ruff run identified an import-order error.

## 1.0.0 — 2026-12-24

### Added
- Responsive dashboard for overview, hotspot review, forecast, resource planning, and model/data transparency.
- Synthetic zone-month sample observations and strict aggregate CSV validation.
- Explainable relative index, baseline aggregate forecast, and deterministic allocation scenario.
- Read-only WSGI API with bounded inputs and browser security headers.
- Automated tests, GitHub Actions CI, Docker packaging, and Docker Compose.
- Architecture, model card, data dictionary, security, contribution, plan, and progress documentation.

### Safety
- Excludes person-level crime prediction, suspect scoring, surveillance targeting, and automated enforcement.
- Labels demo observations and forecast ranges as synthetic and illustrative.
