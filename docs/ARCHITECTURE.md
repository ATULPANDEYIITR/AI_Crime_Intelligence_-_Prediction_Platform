# Architecture

## Overview

The browser loads static HTML, CSS, and JavaScript and calls read-only JSON routes on a Python WSGI service. The service validates a zone-month CSV at startup and calculates requested aggregate analytics in memory.

    Browser
      ├── /                    static/index.html
      ├── /static/styles.css   dashboard styles
      ├── /static/app.js       dashboard interactions
      └── /api/*               JSON API
               |
               v
          app.py WSGI
            ├── load_data()          schema and integrity validation
            ├── build_hotspots()     relative zone index
            ├── build_forecast()     baseline forecast
            └── build_resource_plan() allocation scenario
                    |
                    └── data/demo_aggregates.csv

## Runtime

1. Importing app:application loads and validates the configured dataset.
2. Startup fails when required columns, numeric values, duplicate keys, zone metadata, or period coverage are invalid.
3. API requests calculate responses from in-memory aggregate rows.
4. API responses are JSON and not cached; the HTML shell is revalidated.
5. The demo contains no write API, database, external feed, analytics SDK, or browser-side third-party dependency.

## API

- GET /api/health — service and sample-data status.
- GET /api/overview — monthly totals and priority mix.
- GET /api/hotspots?limit=1..50 — ranked zone metrics.
- GET /api/forecast?horizon=1..6 — aggregate baseline and illustrative bounds.
- GET /api/resource-plan?units=1..500 — deterministic allocation scenario.

Invalid values return 400, unknown routes return 404, non-GET methods return 405, and unexpected errors return a generic 500.

## Deployment

Local development uses the Python standard-library WSGI server bound to loopback. The container uses Gunicorn, non-root execution, a read-only filesystem, a temporary directory, dropped Linux capabilities, a health check, and a loopback-published host port.

## Scaling boundary

This version does not include a database, ingestion pipeline, cache, tenant model, or access-control layer. Any future operational service requires approved provenance, identity and authorization, audit history, retention, monitoring, privacy review, and a new threat model.
