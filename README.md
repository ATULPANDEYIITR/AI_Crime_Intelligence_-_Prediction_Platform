# AI Crime Intelligence & Prediction Platform

A privacy-first, zone-level public-safety analytics workbench for spatiotemporal trend review, transparent baseline evaluation, hotspot analysis, aggregate reporting, and non-punitive service planning.

> **Important use boundary:** the repository ships with synthetic demonstration data. The platform does not identify people, predict individual criminality, create suspect scores, or make enforcement decisions. Relative indices are not probabilities. Forecasts and model comparisons are descriptive planning aids only. Human review, local context, data-quality checks, community input, and equity assessment are required before real-world planning use.

## Advanced capabilities

- Responsive eight-view workspace: Overview, Hotspot review, Forecast, Resource planning, Model & data, Analytics lab, Data quality, and Insight studio.
- Strict zone-month aggregate CSV validation with complete-panel and consecutive-month checks.
- Vibrant responsive interface with persistent light/dark themes, mobile navigation, keyboard helpers, accessible feedback toasts, and animated transitions.
- Interactive activity chart with selectable 3/6/12-month windows and area, line, or bar rendering.
- Rule-based Insight Studio with derived aggregate signals and a downloadable text briefing.
- Transparent relative zone index using recent aggregate volume and a bounded short-term trend.
- Three baseline forecasting methods: last observation, trailing three-month mean, and trend-adjusted mean.
- Expanding-window, one-month-ahead historical backtesting with MAE, RMSE, weighted absolute percentage error (WAPE), and bias.
- Automatic baseline selection by historical WAPE, with MAE tie-breaking.
- Planning ranges based on observed rolling-origin absolute errors. These are not calibrated prediction intervals.
- Rolling three- and six-month indicators, population-normalized rates, and top-three zone concentration.
- Explicit dataset quality checks and an honest fairness status of not assessed.
- Aggregate CSV exports for monthly trends, zone summaries, and forecasts, with spreadsheet-formula prefix neutralization.
- Dataset provenance with a SHA-256 fingerprint, schema version, and aggregate scope; filesystem paths are withheld.
- Privacy-conscious request IDs, server timing, and structured route-level logs that omit query strings and payloads.
- Machine-readable OpenAPI 3.1 contract at `docs/openapi.json`.
- Read-only JSON API, bounded inputs, security headers, GitHub Actions CI, and hardened Docker packaging.

## Quick start

Requirements: Python 3.11 or newer.

    python app.py

Validate the configured aggregate dataset before startup or when reviewing a new CSV:

    python -m scripts.validate_dataset --json

Open http://127.0.0.1:8000.

Run all checks:

    python -m unittest discover -v
    python -m scripts.benchmark_api --iterations 30 --warmup 3 --max-p95-ms 500
    python -m scripts.audit_accessibility
    python -m compileall -q app.py analytics.py tests
    node --check static/app.js

The development application and analytics use the Python standard library. Node.js is optional and only needed for the browser JavaScript syntax check.

## Dashboard workflow

1. **Overview:** latest completed month, aggregate volume, priority distribution, and zone activity.
2. **Hotspot review:** relative index, recent counts, rates, and trend direction.
3. **Forecast:** choose a 1–6 month horizon. The default method is selected by historical WAPE across expanding-window one-month-ahead tests.
4. **Resource planning:** choose 1–500 generic support-planning units and explore a proportional scenario.
5. **Model & data:** review formulas, assumptions, limitations, and prohibited uses.
6. **Analytics lab:** compare baseline errors, rolling averages, normalized rates, and latest-period concentration.
7. **Data quality:** inspect schema, completeness, continuity, denominator coverage, and fairness limitations.
8. **Insight studio:** review deterministic summaries of monthly movement, area-level relative signals, historical baseline performance, and data completeness; export a text briefing.

## Dataset validation CLI

The standard-library CLI validates a custom aggregate CSV using the same strict loader as the application. It emits a concise report by default or machine-readable JSON with `--json`. Exit codes are `0` for valid, `1` for review, and `2` for invalid data. Output contains a SHA-256 fingerprint and aggregate scope but never discloses the input filesystem path.

    python -m scripts.validate_dataset path/to/aggregate.csv --json

## API

All endpoints are read-only GET routes. Invalid query parameters return 400; unknown routes return 404; other HTTP methods return 405.

| Endpoint | Query parameters | Purpose |
|---|---|---|
| /api/health | none | Runtime and dataset health |
| /api/overview | none | Period totals, zone count, priority mix, and series |
| /api/hotspots | limit=1..50 | Ranked aggregate zone metrics |
| /api/analytics | none | Rolling indicators, rate, concentration, and time series |
| /api/model-evaluation | none | Expanding-window baseline comparison |
| /api/quality | none | Data-quality and governance diagnostics |
| /api/provenance | none | SHA-256 file identity, schema version, and aggregate dataset scope |
| /api/forecast | horizon=1..6, method=auto or baseline name | Aggregate forecast and historical error basis |
| /api/resource-plan | units=1..500 | Non-punitive planning allocation scenario |
| /api/export.csv | report=monthly, zones, or forecast; horizon=1..6 | Download aggregate CSV report |

Supported explicit forecast methods are last_observation, trailing_3_month_mean, and trend_adjusted_mean. Use method=auto to select the lowest WAPE baseline from historical holdouts.

Examples:

    curl http://127.0.0.1:8000/api/analytics
    curl http://127.0.0.1:8000/api/model-evaluation
    curl "http://127.0.0.1:8000/api/forecast?horizon=3&method=auto"
    curl "http://127.0.0.1:8000/api/resource-plan?units=24"
    curl -OJ "http://127.0.0.1:8000/api/export.csv?report=monthly"

## Analytics methodology

### Backtest

The model-evaluation routine uses an expanding historical window. It starts after six months of history and predicts one month at a time. Each candidate uses only observations available before that test month. It compares last observation, trailing three-month mean, and trend-adjusted mean.

Metrics are mean absolute error (MAE), root mean squared error (RMSE), WAPE and signed bias. Automatic selection minimizes WAPE; MAE is a tie-breaker. A short synthetic time series can make these metrics unstable. They must not be represented as evidence of field accuracy.

### Forecast ranges

The displayed planning range uses the 80th percentile of the selected method's observed one-step absolute backtest errors, scaled by the square root of the forecast horizon. When no backtest windows are available, the latest three-month population standard deviation is used. Neither method yields a calibrated statistical prediction interval.

### Rates and concentration

The latest-period rate per 1,000 divides the total aggregate count by the supplied population denominator in thousands. The top-three share describes the share of the latest period total in the three highest-count zones. Both depend on valid denominators, consistent geography, reporting practice, and complete observations. Neither indicates cause or an individual-level likelihood.

## Configuration

Copy .env.example to .env when using Docker Compose. The local Python server reads variables directly; no dotenv package is required.

| Variable | Default | Description |
|---|---|---|
| APP_HOST | 127.0.0.1 | Development server bind address. |
| APP_PORT | 8000 | Development server port, valid range 1–65535. |
| CRIME_DATA_PATH | data/demo_aggregates.csv | Optional path to a validated aggregate CSV. |

A custom CSV must contain exactly: month, zone_id, zone_name, incidents, area_sq_km, population_1000. Month format is YYYY-MM. Counts must be non-negative; area and population must be positive and finite. Every zone must appear exactly once in every consecutive month with stable metadata. Use only documented, lawfully obtained aggregate observations. Do not add names, identifiers, addresses, case narratives, or person-level fields.

## Architecture

The browser loads same-origin HTML, CSS, and JavaScript modules and calls a Python WSGI service. app.py validates input, exposes read-only endpoints, and serves static files. analytics.py implements time-series diagnostics, baseline backtesting, forecast selection, rates, concentration, and data-quality summaries. Analytics are computed in memory from the validated CSV.

See `docs/ARCHITECTURE.md`, `docs/MODEL_CARD.md`, `docs/DATA_DICTIONARY.md`, `docs/THREAT_MODEL.md`, `docs/OPERATIONS.md`, `docs/RELEASE_READINESS.md`, `docs/DEVELOPMENT_ROADMAP.md`, and `docs/openapi.json`.

## Accessibility structure audit

Run `python -m scripts.audit_accessibility` to check document semantics, landmark labels, skip navigation, form labels, button names, chart descriptions, image alt attributes, and duplicate IDs. This automated check does not replace keyboard, contrast, zoom, browser, or assistive-technology testing. See `docs/ACCESSIBILITY.md`.

## Performance smoke test

The standard-library benchmark exercises ten representative read-only API routes in-process and reports p50, p95, maximum latency, and response size. CI enforces a conservative 500 ms p95 smoke budget per route. This is a regression check only; it is not a production capacity or network-latency claim.

## Docker deployment

Copy .env.example to .env, then run:

    docker compose up --build -d
    docker compose ps
    curl http://127.0.0.1:8000/api/health

Stop with docker compose down. The container runs Gunicorn as a non-root user, drops Linux capabilities, uses a read-only root filesystem, and publishes the host port on loopback by default.

Do not publish this demo as an operational public-safety system. Before operational use, complete identity/access, audit, privacy, security, model-risk, legal, community, and data-governance reviews.

## CI and tests

GitHub Actions runs Ruff lint, Python tests, Python compilation, JavaScript syntax validation, and a Docker build on pushes and pull requests to main.

## Troubleshooting

- **Port in use:** set APP_PORT to another available port for local development.
- **Dashboard has no data:** inspect /api/health and confirm the CSV path exists.
- **Dataset rejected:** check exact columns, month format, duplicate zone-month keys, stable metadata, consecutive complete periods, and numeric constraints.
- **Forecast returns 400:** horizon must be a whole number from 1 through 6; method must be auto or a supported baseline.
- **Resource plan returns 400:** units must be a whole number from 1 through 500.
- **CSV export fails:** report must be monthly, zones, or forecast.
- **Container unhealthy:** inspect docker compose logs --tail=100 web and verify port and data-file settings.

## Responsible use

The application is aggregate-only and read-only. It must not be repurposed for suspect identification, individual risk scoring, predictive policing against people or protected groups, surveillance targeting, or automated enforcement.

This is a demonstration platform, not a validated crime-prediction model and not certified for operational use. A healthy data-quality report does not prove representativeness, lawful provenance, accuracy, fairness, or fitness for operational use.
