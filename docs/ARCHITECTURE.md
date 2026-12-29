# Architecture

## Overview

The browser loads static HTML, CSS, and JavaScript and calls read-only JSON routes on a Python WSGI service. The service validates a zone-month CSV at startup and calculates aggregate analytics in memory.

    Browser
      ├── /                    static/index.html
      ├── /static/styles.css   dashboard styles
      ├── /static/app.js       dashboard interactions
      ├── /static/provenance.js  dataset identity UI module
      └── /api/*               read-only JSON and CSV API
               |
               v
          app.py WSGI
            ├── load_data()               schema and integrity validation
            ├── build_hotspots()          relative zone summary
            ├── build_resource_plan()     planning scenario
            └── analytics.py
                 ├── build_model_evaluation()
                 ├── build_advanced_forecast()
                 ├── build_analytics_summary()
                 └── build_quality_report()
                      |
                      └── data/demo_aggregates.csv

## Runtime

1. Importing app:application loads and validates the configured dataset.
2. The loader requires exact approved columns, finite denominators, non-negative counts, unique zone-month keys, stable zone metadata, a complete zone-month panel, and consecutive monthly periods.
3. API requests calculate responses from in-memory observations.
4. JSON and CSV responses are marked no-store. CSV export prefixes dangerous spreadsheet formula characters in externally supplied zone labels.
5. The application has no write API, database, external feed, analytics SDK, or browser-side third-party dependency.

## API

- GET /api/health — service and sample-data status.
- GET /api/overview — monthly totals and priority mix.
- GET /api/hotspots?limit=1..50 — ranked zone metrics.
- GET /api/analytics — rolling indicators, rates, concentration and time series.
- GET /api/model-evaluation — expanding-window baseline comparison.
- GET /api/quality — schema, panel, period and denominator diagnostics plus fairness caveat.
- GET /api/provenance — SHA-256 fingerprint, schema version, and aggregate scope without filesystem path disclosure.
- GET /api/forecast?horizon=1..6&method=auto|... — baseline forecast with historical error basis.
- GET /api/resource-plan?units=1..500 — deterministic allocation scenario.
- GET /api/export.csv?report=monthly|zones|forecast — downloadable aggregate report.

Invalid values return 400, unknown routes return 404, non-GET methods return 405, and unexpected errors return a generic 500.

## Analytics module

analytics.py contains pure functions over validated aggregate observations. Baselines are evaluated with an expanding-window one-step-ahead holdout. Automatic selection minimizes WAPE with MAE as a tie-breaker. Forecast ranges derive from historical absolute errors when available and are explicitly not calibrated prediction intervals.

`provenance.py` builds dataset identity metadata from source bytes and validated records. `static/provenance.js` is an independently analyzable ES module responsible for safely rendering and copying the fingerprint. `observability.py` wraps WSGI requests, generates correlation IDs, adds timing headers, and writes structured access events without query strings or request bodies. `docs/openapi.json` is the machine-readable API contract.

## Deployment

Local development uses the Python standard-library WSGI server bound to loopback. The container uses Gunicorn, non-root execution, a read-only filesystem, a temporary directory, dropped Linux capabilities, a health check, and a loopback-published host port.

## Scaling boundary

`scripts/validate_dataset.py` exposes the same strict aggregate loader as a command-line quality gate for human and automated dataset review.

This version does not include a database, ingestion pipeline, cache, tenant model, or access-control layer. Any future operational service requires approved data provenance, identity and authorization, audit history, retention, monitoring, privacy review, independent evaluation, and a new threat model.

## Resource budgets

The aggregate CSV loader rejects inputs larger than 32 MiB, 120,000 data rows, 5,000 distinct zones, or 240 consecutive monthly periods. It requires an exact six-column aggregate schema and non-negative ASCII integer incident counts. The WSGI API rejects query strings longer than 2,048 characters before parsing. These ceilings limit accidental or abusive resource consumption; they are not a capacity guarantee for a hosted service.

`scripts/benchmark_api.py` runs repeatable in-process WSGI latency checks across the read-only endpoints. It adds no runtime dependency and is intentionally not presented as a network or concurrency benchmark.
