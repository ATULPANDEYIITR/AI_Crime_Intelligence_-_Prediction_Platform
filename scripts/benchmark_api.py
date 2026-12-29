"""Repeatable in-process latency smoke benchmark for the read-only WSGI API."""
from __future__ import annotations

import argparse
import io
import json
import math
import time
from typing import Any

from app import application

SCENARIOS = {
    "health": ("/api/health", ""),
    "overview": ("/api/overview", ""),
    "hotspots": ("/api/hotspots", "limit=50"),
    "analytics": ("/api/analytics", ""),
    "model_evaluation": ("/api/model-evaluation", ""),
    "quality": ("/api/quality", ""),
    "provenance": ("/api/provenance", ""),
    "forecast": ("/api/forecast", "horizon=3&method=auto"),
    "resource_plan": ("/api/resource-plan", "units=24"),
    "csv_export": ("/api/export.csv", "report=monthly"),
}


def percentile(samples: list[float], fraction: float) -> float:
    """Return a linearly interpolated percentile for a non-empty sample."""
    if not samples:
        raise ValueError("at least one latency sample is required")
    if not 0 <= fraction <= 1:
        raise ValueError("percentile fraction must be between 0 and 1")
    ordered = sorted(samples)
    position = (len(ordered) - 1) * fraction
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def request_bytes(path: str, query: str) -> int:
    """Execute one request directly against the WSGI entry point."""
    response: dict[str, Any] = {}

    def start_response(status: str, headers: list[tuple[str, str]], exc_info: Any = None) -> None:
        response["status"] = status
        response["headers"] = headers

    environ = {
        "REQUEST_METHOD": "GET",
        "PATH_INFO": path,
        "QUERY_STRING": query,
        "SERVER_NAME": "localhost",
        "SERVER_PORT": "8000",
        "SERVER_PROTOCOL": "HTTP/1.1",
        "wsgi.version": (1, 0),
        "wsgi.url_scheme": "http",
        "wsgi.input": io.BytesIO(),
        "wsgi.errors": io.StringIO(),
        "wsgi.multithread": False,
        "wsgi.multiprocess": False,
        "wsgi.run_once": False,
    }
    body = b"".join(application(environ, start_response))
    status = int(response.get("status", "500").split(" ", 1)[0])
    if status != 200:
        raise RuntimeError(f"Benchmark request {path} returned HTTP {status}")
    return len(body)


def run_benchmarks(
    iterations: int = 30,
    warmup: int = 3,
    max_p95_ms: float | None = None,
) -> dict[str, Any]:
    """Measure representative API routes and optionally enforce a p95 budget."""
    if isinstance(iterations, bool) or not isinstance(iterations, int) or not 1 <= iterations <= 1_000:
        raise ValueError("iterations must be a whole number from 1 to 1,000")
    if isinstance(warmup, bool) or not isinstance(warmup, int) or not 0 <= warmup <= 100:
        raise ValueError("warmup must be a whole number from 0 to 100")
    if max_p95_ms is not None and (
        isinstance(max_p95_ms, bool) or not math.isfinite(max_p95_ms) or max_p95_ms <= 0
    ):
        raise ValueError("max_p95_ms must be a positive finite number")

    measurements: dict[str, Any] = {}
    for name, (path, query) in SCENARIOS.items():
        for _ in range(warmup):
            request_bytes(path, query)

        samples: list[float] = []
        response_size = 0
        for _ in range(iterations):
            started = time.perf_counter()
            response_size = request_bytes(path, query)
            samples.append((time.perf_counter() - started) * 1_000)

        p50 = percentile(samples, 0.50)
        p95 = percentile(samples, 0.95)
        measurements[name] = {
            "path": path,
            "iterations": iterations,
            "response_bytes": response_size,
            "p50_ms": round(p50, 3),
            "p95_ms": round(p95, 3),
            "max_ms": round(max(samples), 3),
            "within_budget": max_p95_ms is None or p95 <= max_p95_ms,
        }

    return {
        "benchmark_version": "1.0",
        "dataset_scope": "bundled_synthetic_demo",
        "measurement_mode": "in_process_wsgi",
        "warmup_requests_per_route": warmup,
        "measured_requests_per_route": iterations,
        "max_p95_ms": max_p95_ms,
        "total_measured_requests": iterations * len(SCENARIOS),
        "passed": all(item["within_budget"] for item in measurements.values()),
        "routes": measurements,
        "limitations": (
            "In-process measurements are regression smoke signals, not production capacity, "
            "network latency, concurrency, or service-level guarantees."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=30)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--max-p95-ms", type=float, default=500.0)
    args = parser.parse_args(argv)
    report = run_benchmarks(args.iterations, args.warmup, args.max_p95_ms)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
