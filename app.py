"""Aggregate-only public-safety analytics API and WSGI entry point."""
from __future__ import annotations

import csv
import json
import logging
import math
import os
import re
from collections import defaultdict
from datetime import datetime
from io import StringIO
from itertools import pairwise
from pathlib import Path
from statistics import mean
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from analytics import (
    MODEL_METHODS,
    build_advanced_forecast,
    build_analytics_summary,
    build_model_evaluation,
    build_quality_report,
)
from observability import RequestTelemetry
from provenance import build_dataset_provenance

ROOT = Path(__file__).resolve().parent
DATA_PATH = Path(os.getenv("CRIME_DATA_PATH") or ROOT / "data" / "demo_aggregates.csv")
STATIC = ROOT / "static"
FIELDS = {"month", "zone_id", "zone_name", "incidents", "area_sq_km", "population_1000"}
MAX_DATASET_BYTES = 32 * 1024 * 1024
MAX_DATASET_ROWS = 120_000
MAX_DATASET_ZONES = 5_000
MAX_DATASET_MONTHS = 240
MAX_QUERY_STRING_LENGTH = 2_048
LOG = logging.getLogger("crime_intelligence")
SECURITY_HEADERS = [
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    ("Permissions-Policy", "camera=(), microphone=(), geolocation=()"),
    ("X-Frame-Options", "DENY"),
    ("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"),
]


class DatasetError(ValueError):
    pass


class InputError(ValueError):
    pass


def load_data(path: str | Path = DATA_PATH) -> list[dict]:
    """Load only a complete, strictly aggregated zone-month CSV."""
    source = Path(path)
    if not source.is_file():
        raise DatasetError("Aggregate dataset was not found.")
    try:
        source_size = source.stat().st_size
    except OSError as exc:
        raise DatasetError("Aggregate dataset could not be read.") from exc
    if source_size > MAX_DATASET_BYTES:
        raise DatasetError("Aggregate dataset exceeds the 32 MiB file-size limit.")
    records, seen, metadata = [], set(), {}
    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        if len(headers) != len(FIELDS) or set(headers) != FIELDS:
            raise DatasetError("CSV columns must exactly match the approved aggregate schema.")
        for line, row in enumerate(reader, 2):
            if line - 1 > MAX_DATASET_ROWS:
                raise DatasetError("Aggregate dataset exceeds the 120,000-row limit.")
            if None in row or any(value is None for value in row.values()):
                raise DatasetError(f"Line {line}: row does not match the approved column count.")
            month, zone_id, zone_name = row["month"].strip(), row["zone_id"].strip(), row["zone_name"].strip()
            if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month) or not zone_id or not zone_name:
                raise DatasetError(f"Line {line}: invalid month or missing zone metadata.")
            try:
                datetime.strptime(month, "%Y-%m")
            except ValueError as exc:
                raise DatasetError(f"Line {line}: month is not a valid calendar month.") from exc
            raw_incidents = row["incidents"].strip()
            if not re.fullmatch(r"[0-9]{1,12}", raw_incidents):
                raise DatasetError(f"Line {line}: incident count must be a non-negative whole number.")
            try:
                incidents = int(raw_incidents)
                area = float(row["area_sq_km"])
                population = float(row["population_1000"])
            except ValueError as exc:
                raise DatasetError(f"Line {line}: invalid numeric value.") from exc
            if incidents < 0 or not math.isfinite(area) or not math.isfinite(population) or area <= 0 or population <= 0:
                raise DatasetError(f"Line {line}: counts or denominators are outside the allowed range.")
            if len(zone_id) > 32 or len(zone_name) > 100:
                raise DatasetError(f"Line {line}: zone label exceeds the supported length.")
            key = (month, zone_id)
            if key in seen:
                raise DatasetError(f"Line {line}: duplicate zone-month observation.")
            seen.add(key)
            details = (zone_name, area, population)
            if zone_id in metadata and metadata[zone_id] != details:
                raise DatasetError(f"Line {line}: zone metadata must remain stable.")
            if zone_id not in metadata and len(metadata) >= MAX_DATASET_ZONES:
                raise DatasetError("Aggregate dataset exceeds the 5,000-zone limit.")
            metadata[zone_id] = details
            records.append({"month": month, "zone_id": zone_id, "zone_name": zone_name,
                            "incidents": incidents, "area_sq_km": area, "population_1000": population})
    months = sorted({row["month"] for row in records})
    if len(months) > MAX_DATASET_MONTHS:
        raise DatasetError("Aggregate dataset exceeds the 240-month history limit.")
    serials = [int(value[:4]) * 12 + int(value[5:]) for value in months]
    if any(right - left != 1 for left, right in pairwise(serials)):
        raise DatasetError("Monthly observations must be consecutive with no gaps.")
    if len(months) < 6 or not records or len(records) != len(months) * len(metadata):
        raise DatasetError("Dataset must contain at least six complete monthly periods for every zone.")
    return sorted(records, key=lambda row: (row["month"], row["zone_id"]))


def group_zones(records: list[dict]) -> dict[str, list[dict]]:
    grouped = defaultdict(list)
    for row in records:
        grouped[row["zone_id"]].append(row)
    return dict(grouped)


def build_hotspots(records: list[dict]) -> list[dict]:
    metrics = []
    for rows in group_zones(records).values():
        recent = [row["incidents"] for row in rows[-3:]]
        previous = [row["incidents"] for row in rows[-6:-3]]
        current, prior = mean(recent), mean(previous)
        change = ((current - prior) / prior * 100) if prior else 0.0
        last = rows[-1]
        metrics.append({
            "zone_id": last["zone_id"], "zone_name": last["zone_name"],
            "recent_3_months": sum(recent), "recent_monthly_average": round(current, 2),
            "change_pct": round(change, 1), "rate_per_1000": round(current / last["population_1000"], 3),
        })
    maximum = max((item["recent_monthly_average"] for item in metrics), default=1) or 1
    for item in metrics:
        trend = max(-50.0, min(50.0, item["change_pct"]))
        index = round(100 * (0.70 * item["recent_monthly_average"] / maximum + 0.30 * (trend + 50) / 100))
        item["risk_index"] = max(0, min(100, index))
        item["priority"] = "High" if index >= 70 else "Moderate" if index >= 40 else "Low"
        item["trend"] = "Rising" if item["change_pct"] >= 5 else "Declining" if item["change_pct"] <= -5 else "Stable"
    return sorted(metrics, key=lambda item: (-item["risk_index"], -item["recent_3_months"], item["zone_name"]))


def build_overview(records: list[dict]) -> dict:
    months = sorted({row["month"] for row in records})
    totals = [{"month": month, "incidents": sum(r["incidents"] for r in records if r["month"] == month)} for month in months]
    latest, previous = totals[-1], totals[-2]
    change = ((latest["incidents"] - previous["incidents"]) / previous["incidents"] * 100) if previous["incidents"] else 0
    zones = build_hotspots(records)
    return {
        "dataset": "synthetic_demo", "latest_period": latest["month"],
        "latest_month_total": latest["incidents"], "previous_month_total": previous["incidents"],
        "month_over_month_change_pct": round(change, 1), "zone_count": len(zones),
        "high_priority_zones": sum(z["priority"] == "High" for z in zones),
        "months": totals, "hotspots": zones,
        "method": "Relative index = 70% normalized recent 3-month volume + 30% bounded 3-month trend.",
    }


def build_forecast(records: list[dict], horizon: int = 3) -> dict:
    if isinstance(horizon, bool) or not isinstance(horizon, int) or not 1 <= horizon <= 6:
        raise InputError("horizon must be a whole number from 1 to 6.")
    months = sorted({row["month"] for row in records})
    totals = [sum(r["incidents"] for r in records if r["month"] == month) for month in months]
    recent, previous = totals[-3:], totals[-6:-3]
    baseline, slope = mean(recent), (mean(recent) - mean(previous)) / 3
    volatility = math.sqrt(mean((value - baseline) ** 2 for value in recent))
    year, month = map(int, months[-1].split("-"))
    points = []
    for step in range(1, horizon + 1):
        serial = year * 12 + month - 1 + step
        target_year, target_month = serial // 12, serial % 12 + 1
        expected = max(0, round(baseline + slope * step))
        margin = max(2, round(volatility + expected * 0.15))
        points.append({"month": f"{target_year:04d}-{target_month:02d}", "expected": expected,
                       "lower": max(0, expected - margin), "upper": expected + margin})
    return {"based_on_period": months[-1], "horizon": horizon, "forecasts": points,
            "method": "Latest 3-month average plus the recent-versus-prior 3-month average trend.",
            "disclaimer": "Illustrative planning ranges, not calibrated confidence intervals."}


def build_resource_plan(records: list[dict], units: int = 20) -> dict:
    if isinstance(units, bool) or not isinstance(units, int) or not 1 <= units <= 500:
        raise InputError("units must be a whole number from 1 to 500.")
    zones = build_hotspots(records)
    weights = [max(1, zone["recent_3_months"]) for zone in zones]
    exact = [units * weight / sum(weights) for weight in weights]
    counts = [int(value) for value in exact]
    remaining = units - sum(counts)
    order = sorted(range(len(zones)), key=lambda i: (-(exact[i] - counts[i]), zones[i]["zone_name"]))
    for index in order[:remaining]:
        counts[index] += 1
    return {"units": units, "allocations": [
        {"zone_id": zone["zone_id"], "zone_name": zone["zone_name"], "units": count,
         "risk_index": zone["risk_index"], "priority": zone["priority"]}
        for zone, count in zip(zones, counts, strict=True)
    ], "guardrail": "Scenario aid only. Review community needs, equity, local context, and service capacity before action."}


def csv_response(start_response, filename: str, content: str) -> list[bytes]:
    body = ("\ufeff" + content).encode("utf-8")
    headers = SECURITY_HEADERS + [
        ("Content-Type", "text/csv; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Content-Disposition", f'attachment; filename="{filename}"'),
        ("Cache-Control", "no-store"),
    ]
    start_response("200 OK", headers)
    return [body]


def safe_csv_cell(value):
    """Neutralize spreadsheet formula prefixes in externally supplied text."""
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def build_csv_export(records: list[dict], report: str, horizon: int = 3) -> str:
    output = StringIO(newline="")
    writer = csv.writer(output)
    if report == "monthly":
        data = build_analytics_summary(records)["series"]
        writer.writerow(["month", "incident_count", "month_over_month_change_pct", "rolling_3_month_average"])
        for row in data:
            writer.writerow([row["month"], row["incidents"], row["month_over_month_change_pct"],
                             row["rolling_3_month_average"]])
    elif report == "zones":
        writer.writerow(["zone_id", "zone_name", "recent_3_month_count", "recent_monthly_average",
                         "change_pct", "rate_per_1000", "relative_index", "priority", "trend"])
        for row in build_hotspots(records):
            writer.writerow([safe_csv_cell(row["zone_id"]), safe_csv_cell(row["zone_name"]),
                             row["recent_3_months"], row["recent_monthly_average"], row["change_pct"],
                             row["rate_per_1000"], row["risk_index"], row["priority"], row["trend"]])
    elif report == "forecast":
        forecast = build_advanced_forecast(records, horizon=horizon)
        writer.writerow(["month", "selected_method", "expected_aggregate_count", "lower_planning_bound",
                         "upper_planning_bound"])
        for row in forecast["forecasts"]:
            writer.writerow([row["month"], forecast["selected_method"], row["expected"], row["lower"], row["upper"]])
    else:
        raise InputError("report must be monthly, zones, or forecast.")
    return output.getvalue()


def json_response(start_response, status: str, payload: dict) -> list[bytes]:
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    headers = SECURITY_HEADERS + [("Content-Type", "application/json; charset=utf-8"),
                                  ("Content-Length", str(len(body))), ("Cache-Control", "no-store")]
    start_response(status, headers)
    return [body]


def create_app(records: list[dict] | None = None):
    observations = records if records is not None else load_data()
    assets = {"/": (STATIC / "index.html", "text/html; charset=utf-8"),
              "/static/styles.css": (STATIC / "styles.css", "text/css; charset=utf-8"),
              "/static/app.js": (STATIC / "app.js", "text/javascript; charset=utf-8"),
              "/static/provenance.js": (STATIC / "provenance.js", "text/javascript; charset=utf-8"),
              "/static/ui.js": (STATIC / "ui.js", "text/javascript; charset=utf-8")}

    def application(environ, start_response):
        if environ.get("REQUEST_METHOD", "GET").upper() != "GET":
            return json_response(start_response, "405 Method Not Allowed", {"error": "Only GET is supported."})
        path = environ.get("PATH_INFO", "/")
        raw_query = environ.get("QUERY_STRING", "")
        if len(raw_query) > MAX_QUERY_STRING_LENGTH:
            return json_response(start_response, "414 URI Too Long", {"error": "Query string exceeds the 2,048-character limit."})
        try:
            query = parse_qs(raw_query, keep_blank_values=True, max_num_fields=16)
        except ValueError:
            return json_response(start_response, "400 Bad Request", {"error": "Too many query parameters."})
        try:
            if path == "/api/health":
                result = {"status": "ok", "dataset": "synthetic_demo", "latest_period": max(r["month"] for r in observations)}
            elif path == "/api/overview":
                result = build_overview(observations)
            elif path == "/api/hotspots":
                limit = parse_integer(query, "limit", 20, 1, 50)
                result = {"hotspots": build_hotspots(observations)[:limit]}
            elif path == "/api/forecast":
                method_values = query.get("method", ["auto"])
                if len(method_values) != 1 or method_values[0] not in ("auto", *MODEL_METHODS):
                    raise InputError("method must be auto or a supported baseline method.")
                result = build_advanced_forecast(
                    observations,
                    parse_integer(query, "horizon", 3, 1, 6),
                    method_values[0],
                )
            elif path == "/api/analytics":
                result = build_analytics_summary(observations)
            elif path == "/api/model-evaluation":
                result = build_model_evaluation(observations)
            elif path == "/api/quality":
                result = build_quality_report(observations)
            elif path == "/api/provenance":
                result = build_dataset_provenance(DATA_PATH, observations)
            elif path == "/api/export.csv":
                report_values = query.get("report", ["monthly"])
                if len(report_values) != 1:
                    raise InputError("report must be supplied exactly once.")
                horizon = parse_integer(query, "horizon", 3, 1, 6)
                report = report_values[0]
                if report not in ("monthly", "zones", "forecast"):
                    raise InputError("report must be monthly, zones, or forecast.")
                return csv_response(
                    start_response,
                    f"crime-intelligence-{report}.csv",
                    build_csv_export(observations, report, horizon),
                )
            elif path == "/api/resource-plan":
                result = build_resource_plan(observations, parse_integer(query, "units", 20, 1, 500))
            elif path.startswith("/api/"):
                return json_response(start_response, "404 Not Found", {"error": "API route not found."})
            else:
                asset = assets.get(path)
                if asset is None:
                    return json_response(start_response, "404 Not Found", {"error": "Page not found."})
                file_path, content_type = asset
                body = file_path.read_bytes()
                headers = SECURITY_HEADERS + [("Content-Type", content_type), ("Content-Length", str(len(body))),
                                               ("Cache-Control", "no-cache" if path == "/" else "public, max-age=3600")]
                start_response("200 OK", headers)
                return [body]
            return json_response(start_response, "200 OK", result)
        except (InputError, ValueError) as exc:
            return json_response(start_response, "400 Bad Request", {"error": str(exc)})
        except Exception:
            LOG.exception("Unhandled request for %s", path)
            return json_response(start_response, "500 Internal Server Error", {"error": "The request could not be completed."})
    return RequestTelemetry(application, logging.getLogger("crime_intelligence.access"))


def parse_integer(query: dict, key: str, default: int, minimum: int, maximum: int) -> int:
    values = query.get(key)
    if not values:
        return default
    if len(values) != 1 or not values[0] or values[0].strip() != values[0]:
        raise InputError(f"{key} must be supplied exactly once as a whole number.")
    try:
        value = int(values[0])
    except ValueError as exc:
        raise InputError(f"{key} must be a whole number.") from exc
    if not minimum <= value <= maximum:
        raise InputError(f"{key} must be between {minimum} and {maximum}.")
    return value


application = create_app()

if __name__ == "__main__":
    host = os.getenv("APP_HOST", "127.0.0.1")
    try:
        port = int(os.getenv("APP_PORT", "8000"))
    except ValueError as exc:
        raise SystemExit("APP_PORT must be a whole number.") from exc
    if not 1 <= port <= 65535:
        raise SystemExit("APP_PORT must be between 1 and 65535.")
    with make_server(host, port, application) as server:
        print("AI Crime Intelligence listening on " + host + ":" + str(port))
        server.serve_forever()
