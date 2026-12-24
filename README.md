# AI Crime Intelligence & Prediction Platform

A privacy-first, zone-level public-safety analytics workspace for spatiotemporal trend review, transparent baseline forecasting, hotspot analysis, and non-punitive service planning.

> **Important use boundary:** this repository ships with synthetic demonstration data. The platform does not identify people, predict individual criminality, create suspect scores, or make enforcement decisions. Its relative index is not a probability. Human review, local context, data-quality checks, community input, and equity assessment are required before real-world planning use.

## Features

- Responsive dashboard: Overview, Hotspot review, Forecast, Resource planning, and Model & data.
- Strict zone-month aggregate CSV validation.
- Relative hotspot index using recent area-level volume and a bounded trend signal.
- Transparent 1–6 month baseline projection with illustrative planning ranges.
- Proportional planning scenario with deterministic largest-remainder allocation.
- Read-only JSON API, bounded inputs, browser security headers, and local static assets.
- Automated tests, GitHub Actions CI, Docker image, and Compose configuration.

## Quick start

Requirements: Python 3.11 or newer. Start the local server:

    python app.py

Open http://127.0.0.1:8000.

Run checks:

    python -m unittest discover -v
    python -m compileall -q app.py tests
    node --check static/app.js

The local development server and analytics use only the Python standard library.

## Dashboard workflow

1. Overview: latest completed month, aggregate volume, priority distribution, and zone activity.
2. Hotspot review: relative index, recent counts, rates, and trend direction.
3. Forecast: choose a 1–6 month horizon and review expected aggregate counts with illustrative bounds.
4. Resource planning: choose 1–500 generic support-planning units and explore a proportional scenario.
5. Model & data: review dataset scope, formulas, limitations, and prohibited uses.

## API

All endpoints are read-only GET routes. Invalid query parameters return 400; unknown routes return 404; other methods return 405.

| Endpoint | Query parameters | Purpose |
|---|---|---|
| /api/health | none | Runtime and dataset health |
| /api/overview | none | Period totals, zone count, priority mix, and series |
| /api/hotspots | limit=1..50 | Ranked aggregate zone metrics |
| /api/forecast | horizon=1..6 | Aggregate baseline projection |
| /api/resource-plan | units=1..500 | Planning allocation scenario |

Examples:

    curl http://127.0.0.1:8000/api/overview
    curl "http://127.0.0.1:8000/api/forecast?horizon=3"
    curl "http://127.0.0.1:8000/api/resource-plan?units=24"

## Configuration

Copy .env.example to .env when using Docker Compose. The local Python server reads variables directly; no dotenv package is required.

| Variable | Default | Description |
|---|---|---|
| APP_HOST | 127.0.0.1 | Development server bind address. |
| APP_PORT | 8000 | Development server port, valid range 1–65535. |
| CRIME_DATA_PATH | data/demo_aggregates.csv | Optional path to a validated aggregate CSV. |

A custom CSV must contain exactly: month, zone_id, zone_name, incidents, area_sq_km, population_1000. Month format is YYYY-MM. Counts must be non-negative; area and population must be positive and finite. Each zone must appear once per month with stable metadata. Use only documented, lawfully obtained aggregate observations. Do not add names, identifiers, addresses, narratives, or person-level fields.

## Architecture

Browser assets call same-origin WSGI JSON endpoints. The Python service validates the CSV at startup and calculates aggregate summaries in memory. The demo has no database, external API, analytics SDK, or third-party browser dependency.

See docs/ARCHITECTURE.md, docs/MODEL_CARD.md, and docs/DATA_DICTIONARY.md.

## Docker deployment

Copy .env.example to .env, then run:

    docker compose up --build -d
    docker compose ps
    curl http://127.0.0.1:8000/api/health

Stop with docker compose down. The container runs Gunicorn as a non-root user, drops Linux capabilities, uses a read-only root filesystem, and publishes the host port on loopback by default.

Do not publish this demo as an operational public-safety system. Before operational use, complete identity/access, audit, privacy, security, model-risk, legal, and community reviews.

## CI and tests

GitHub Actions runs Ruff lint, Python tests, Python compilation, JavaScript syntax validation, and a Docker build on pushes and pull requests to main.

## Troubleshooting

- Port in use: set APP_PORT to another available port for local development.
- Dashboard has no data: inspect /api/health and confirm the CSV path exists.
- Dataset rejected: check exact columns, month format, duplicate zone-month keys, stable metadata, complete periods, and numeric constraints.
- Forecast returns 400: horizon must be a whole number from 1 through 6.
- Resource plan returns 400: units must be a whole number from 1 through 500.
- Container unhealthy: inspect docker compose logs --tail=100 web and verify the port and data-file settings.

## Responsible use

The demo is read-only and aggregate-only. It must not be repurposed for suspect identification, individual risk scoring, predictive policing against people or protected groups, surveillance targeting, or automated enforcement.

This is a demonstration platform, not a validated crime-prediction model and not certified for operational use. PLAN.md and PROGRESS.md record remaining prerequisites.
