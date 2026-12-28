"""Privacy-conscious WSGI request tracing with structured access events."""
from __future__ import annotations

import json
import logging
import time
import uuid
from collections.abc import Callable, Iterable
from typing import Any


class RequestTelemetry:
    """Wrap a WSGI application without recording query strings or user payloads."""

    KNOWN_ROUTES = frozenset({
        "/",
        "/api/health",
        "/api/overview",
        "/api/hotspots",
        "/api/forecast",
        "/api/analytics",
        "/api/model-evaluation",
        "/api/quality",
        "/api/provenance",
        "/api/resource-plan",
        "/api/export.csv",
    })

    def __init__(self, application: Callable[..., Iterable[bytes]], logger: logging.Logger) -> None:
        self.application = application
        self.logger = logger

    @classmethod
    def _route_label(cls, path: str) -> str:
        if path in cls.KNOWN_ROUTES:
            return path
        if path.startswith("/static/"):
            return "/static/*"
        if path.startswith("/api/"):
            return "/api/*"
        return "/other"

    def __call__(self, environ: dict[str, Any], start_response: Callable[..., Any]) -> Iterable[bytes]:
        request_id = uuid.uuid4().hex
        started = time.perf_counter()
        method = str(environ.get("REQUEST_METHOD", "GET")).upper()[:16]
        route = self._route_label(str(environ.get("PATH_INFO", "/")))
        state: dict[str, int] = {"status_code": 500}
        environ["crime_intelligence.request_id"] = request_id

        def traced_start_response(status: str, headers: list[tuple[str, str]], exc_info: Any = None):
            try:
                state["status_code"] = int(status.split(" ", 1)[0])
            except (ValueError, IndexError):
                state["status_code"] = 500
            duration_ms = max(0.0, (time.perf_counter() - started) * 1000)
            safe_headers = [
                (key, value)
                for key, value in headers
                if key.lower() not in {"x-request-id", "server-timing"}
            ]
            safe_headers.extend([
                ("X-Request-ID", request_id),
                ("Server-Timing", f"app;dur={duration_ms:.2f}"),
            ])
            if exc_info is not None:
                return start_response(status, safe_headers, exc_info)
            return start_response(status, safe_headers)

        def emit_event(outcome: str) -> None:
            event = {
                "event": "http_request",
                "request_id": request_id,
                "method": method,
                "route": route,
                "status_code": state["status_code"],
                "duration_ms": round(max(0.0, (time.perf_counter() - started) * 1000), 3),
                "outcome": outcome,
            }
            self.logger.info(json.dumps(event, sort_keys=True, separators=(",", ":")))

        try:
            response = self.application(environ, traced_start_response)
        except Exception:
            emit_event("application_error")
            raise

        def stream() -> Iterable[bytes]:
            outcome = "complete"
            try:
                yield from response
            except Exception:
                outcome = "stream_error"
                raise
            finally:
                close = getattr(response, "close", None)
                if callable(close):
                    close()
                emit_event(outcome)

        return stream()
