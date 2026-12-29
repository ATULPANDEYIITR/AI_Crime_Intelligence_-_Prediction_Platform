# Operations runbook

## Operating boundary
This runbook covers the synthetic-data demonstration. Docker Compose binds to loopback. Do not expose the service to the public internet or load real incident records without the release gates in RELEASE_READINESS.md.

## Prerequisites and startup
Python 3.11+ or Docker Engine with Compose. No API keys are required.

Local:
```sh
python app.py
```
Open http://127.0.0.1:8000.

Container:
```sh
cp .env.example .env
docker compose up --build -d
docker compose ps
```
The service binds 127.0.0.1:8000, uses a read-only root filesystem, drops Linux capabilities, and enables no-new-privileges. Do not change the bind address without an approved network and identity design.

Stop with `docker compose down`.

## Health and provenance
```sh
curl -i http://127.0.0.1:8000/api/health
curl -i http://127.0.0.1:8000/api/provenance
```
The provenance response includes SHA-256, schema version, row/zone/period counts, and dataset class. It withholds filesystem paths. A hash proves byte identity only.

## Request tracing and logs
Responses carry X-Request-ID and Server-Timing. Structured events include request ID, method, route label, status, duration, and outcome. They exclude query strings, headers, bodies, zone values, and raw non-route paths.

```sh
docker compose logs --tail=100 web
```
Use the request ID to correlate reports with events. Logs are not immutable audit records; restrict host/container log access.

## Data and configuration
The app reads APP_HOST, APP_PORT, and CRIME_DATA_PATH. The bundled data is synthetic. A custom CSV must use the exact six-field aggregate schema documented in README and pass completeness, continuity, numeric, and metadata validation. Never place person-level records in the sample data directory. For containers, custom data must be deliberately mounted or included in the image; host paths are not automatically visible.

## Troubleshooting
| Symptom | Response |
|---|---|
| Port in use | Choose another local port and update Compose mapping consistently |
| Health request fails | Inspect container status and logs |
| Dataset rejected | Verify headers, months, numeric bounds, stable metadata, complete periods, and readability |
| Dashboard cannot load | Check browser network errors, /api/health, and matching static/backend versions |
| CI discovers zero tests | Verify tests/__init__.py and run python -m unittest discover -v |
| Fingerprint changed | Compare dataset bytes and confirm intended source revision |

## Incident response
1. Stop the affected process/container.
2. Preserve deployment metadata and logs under approved retention rules.
3. Do not put sensitive data in public issues or commits.
4. Identify whether code, dependency, host, configuration, or provenance caused the issue.
5. Rebuild from a reviewed commit and rerun tests/security checks before restart.
6. For non-synthetic data exposure, notify the data owner and follow the organization's incident process.

## Backup and recovery
There is no database or mutable application state. Back up only reviewed configuration and approved aggregate source files using protected host backup controls. A Docker image or hash is not a backup. Test recovery before hosted release.

## Performance regression check

Run `python -m scripts.benchmark_api --iterations 30 --warmup 3 --max-p95-ms 500` to measure ten read-only routes using the bundled synthetic dataset. The tool reports per-route p50/p95/max latency and response bytes. The threshold is a CI smoke budget, not an operational service-level objective. Use a controlled load-testing environment before making concurrency or capacity claims.
