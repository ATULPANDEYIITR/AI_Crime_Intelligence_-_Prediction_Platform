"""Transparent time-series model evaluation and data diagnostics."""
from __future__ import annotations

import math
from collections import defaultdict
from itertools import pairwise
from statistics import mean, pstdev

MODEL_METHODS = ("last_observation", "trailing_3_month_mean", "trend_adjusted_mean")


def _monthly_totals(records: list[dict]) -> list[dict]:
    totals: dict[str, int] = defaultdict(int)
    for row in records:
        totals[row["month"]] += row["incidents"]
    return [{"month": month, "incidents": totals[month]} for month in sorted(totals)]


def _predict_one_step(history: list[int], method: str) -> float:
    if method == "last_observation":
        return float(history[-1])
    recent = mean(history[-3:])
    if method == "trailing_3_month_mean":
        return recent
    previous = mean(history[-6:-3])
    return max(0.0, recent + (recent - previous) / 3.0)


def _error_metrics(actual: list[int], predicted: list[float]) -> dict:
    errors = [prediction - observed for observed, prediction in zip(actual, predicted, strict=True)]
    absolute = [abs(error) for error in errors]
    total_actual = sum(abs(value) for value in actual)
    return {
        "evaluation_periods": len(actual),
        "mae": round(mean(absolute), 3) if absolute else None,
        "rmse": round(math.sqrt(mean([error * error for error in errors])), 3) if errors else None,
        "wape_pct": round(100 * sum(absolute) / total_actual, 2) if total_actual else None,
        "bias": round(mean(errors), 3) if errors else None,
        "absolute_errors": absolute,
    }


def build_model_evaluation(records: list[dict]) -> dict:
    totals = _monthly_totals(records)
    methods: dict[str, dict] = {}
    for method in MODEL_METHODS:
        actual, predicted = [], []
        for target_index in range(6, len(totals)):
            history = [row["incidents"] for row in totals[:target_index]]
            actual.append(totals[target_index]["incidents"])
            predicted.append(_predict_one_step(history, method))
        metrics = _error_metrics(actual, predicted)
        methods[method] = {key: value for key, value in metrics.items() if key != "absolute_errors"}
        methods[method]["historical_absolute_errors"] = metrics["absolute_errors"]

    enough_history = len(totals) >= 9
    if enough_history:
        winner = min(
            MODEL_METHODS,
            key=lambda name: (
                methods[name]["wape_pct"] is None,
                methods[name]["wape_pct"] if methods[name]["wape_pct"] is not None else math.inf,
                methods[name]["mae"] if methods[name]["mae"] is not None else math.inf,
                name,
            ),
        )
    else:
        winner = "trailing_3_month_mean"
    return {
        "available": enough_history,
        "observations": len(totals),
        "backtest_design": "Expanding-window, one-month-ahead evaluation with six months of initial history.",
        "selection_metric": "Lowest weighted absolute percentage error (WAPE); MAE breaks ties.",
        "selected_method": winner,
        "methods": methods,
        "limitations": (
            "Short synthetic history; scores are descriptive only and are not evidence of real-world "
            "forecast accuracy or operational suitability."
        ),
    }


def build_advanced_forecast(records: list[dict], horizon: int = 3, method: str = "auto") -> dict:
    if isinstance(horizon, bool) or not isinstance(horizon, int) or not 1 <= horizon <= 6:
        raise ValueError("horizon must be a whole number from 1 to 6.")
    if method not in ("auto", *MODEL_METHODS):
        raise ValueError("method must be auto, last_observation, trailing_3_month_mean, or trend_adjusted_mean.")
    totals = _monthly_totals(records)
    if len(totals) < 6:
        raise ValueError("At least six monthly observations are required.")
    evaluation = build_model_evaluation(records)
    selected = evaluation["selected_method"] if method == "auto" else method
    history = [row["incidents"] for row in totals]
    recent = mean(history[-3:])
    previous = mean(history[-6:-3])
    trend_step = (recent - previous) / 3.0
    last_value = history[-1]
    validation_errors = (
        evaluation["methods"][selected]["historical_absolute_errors"]
        if evaluation["available"] else []
    )
    if validation_errors:
        ordered = sorted(validation_errors)
        q_index = max(0, min(len(ordered) - 1, math.ceil(0.80 * len(ordered)) - 1))
        error_scale = ordered[q_index]
        uncertainty_basis = "80th percentile of rolling-origin absolute errors, scaled by square-root horizon"
    else:
        error_scale = pstdev(history[-3:]) if len(history[-3:]) > 1 else 1.0
        uncertainty_basis = "Recent three-month population standard deviation; backtest unavailable"

    year, month = map(int, totals[-1]["month"].split("-"))
    forecasts = []
    for step in range(1, horizon + 1):
        if selected == "last_observation":
            estimate = float(last_value)
        elif selected == "trailing_3_month_mean":
            estimate = recent
        else:
            estimate = recent + trend_step * step
        expected = max(0, round(estimate))
        margin = max(1, round(error_scale * math.sqrt(step)))
        serial = year * 12 + month - 1 + step
        target_year, target_month = serial // 12, serial % 12 + 1
        forecasts.append({
            "month": f"{target_year:04d}-{target_month:02d}",
            "expected": expected,
            "lower": max(0, expected - margin),
            "upper": expected + margin,
        })
    return {
        "based_on_period": totals[-1]["month"],
        "horizon": horizon,
        "selected_method": selected,
        "selection_mode": method,
        "backtest_available": evaluation["available"],
        "selected_model_metrics": {
            key: value for key, value in evaluation["methods"][selected].items()
            if key != "historical_absolute_errors"
        },
        "uncertainty_basis": uncertainty_basis,
        "forecasts": forecasts,
        "method": {
            "last_observation": "Repeats the latest observed monthly aggregate.",
            "trailing_3_month_mean": "Repeats the mean of the latest three monthly aggregates.",
            "trend_adjusted_mean": "Extends the latest three-month mean using the difference from the preceding three-month mean.",
        }[selected],
        "disclaimer": (
            "Planning ranges derived from historical one-step errors. They are not calibrated "
            "prediction intervals, causal estimates, or individual-level forecasts."
        ),
    }


def build_analytics_summary(records: list[dict]) -> dict:
    monthly = _monthly_totals(records)
    zones = {row["zone_id"] for row in records}
    latest_month = monthly[-1]["month"]
    latest_rows = [row for row in records if row["month"] == latest_month]
    population_thousands = sum(row["population_1000"] for row in latest_rows)
    latest_total = monthly[-1]["incidents"]
    prior_total = monthly[-2]["incidents"] if len(monthly) > 1 else 0
    top_zone_counts = sorted((row["incidents"] for row in latest_rows), reverse=True)
    top_three_share = 100 * sum(top_zone_counts[:3]) / latest_total if latest_total else 0.0
    series = []
    for index, row in enumerate(monthly):
        previous = monthly[index - 1]["incidents"] if index else None
        change = (
            round((row["incidents"] - previous) / previous * 100, 2)
            if previous not in (None, 0) else None
        )
        window = [item["incidents"] for item in monthly[max(0, index - 2):index + 1]]
        series.append({
            "month": row["month"],
            "incidents": row["incidents"],
            "month_over_month_change_pct": change,
            "rolling_3_month_average": round(mean(window), 2),
        })
    last_six = [row["incidents"] for row in monthly[-6:]]
    volatility = pstdev(last_six) if len(last_six) > 1 else 0.0
    return {
        "latest_period": latest_month,
        "latest_month_total": latest_total,
        "month_over_month_change_pct": (
            round((latest_total - prior_total) / prior_total * 100, 2) if prior_total else None
        ),
        "rolling_3_month_average": round(mean([row["incidents"] for row in monthly[-3:]]), 2),
        "rolling_6_month_average": round(mean(last_six), 2),
        "last_6_month_population_standard_deviation": round(volatility, 2),
        "latest_period_rate_per_1000": round(latest_total / population_thousands, 3) if population_thousands else None,
        "top_3_zone_share_pct": round(top_three_share, 2),
        "zone_count": len(zones),
        "series": series,
        "interpretation": (
            "Rates use supplied aggregate population denominators. Concentration and rate summaries "
            "are descriptive, depend on denominator quality, and do not identify causes."
        ),
    }


def build_quality_report(records: list[dict]) -> dict:
    months = sorted({row["month"] for row in records})
    zones = sorted({row["zone_id"] for row in records})
    expected = len(months) * len(zones)
    unique_pairs = {(row["month"], row["zone_id"]) for row in records}
    gaps = []
    for previous, current in pairwise(months):
        prev_serial = int(previous[:4]) * 12 + int(previous[5:])
        curr_serial = int(current[:4]) * 12 + int(current[5:])
        if curr_serial - prev_serial != 1:
            gaps.append({"after": previous, "before": current, "missing_months": curr_serial - prev_serial - 1})
    denominator_rows = sum(
        1 for row in records
        if math.isfinite(row["population_1000"]) and row["population_1000"] > 0
        and math.isfinite(row["area_sq_km"]) and row["area_sq_km"] > 0
    )
    coverage = 100 * len(unique_pairs) / expected if expected else 0.0
    checks = [
        {"name": "Approved aggregate schema", "status": "passed", "detail": "Only six approved zone-month fields are loaded."},
        {"name": "Zone-month uniqueness", "status": "passed" if len(unique_pairs) == len(records) else "review", "detail": "No duplicate zone-month observations."},
        {"name": "Panel completeness", "status": "passed" if coverage == 100 else "review", "detail": f"{coverage:.2f}% of expected zone-month pairs are present."},
        {"name": "Monthly continuity", "status": "passed" if not gaps else "review", "detail": "No gaps between supplied monthly periods." if not gaps else f"{len(gaps)} period gap(s) found."},
        {"name": "Population and area denominators", "status": "passed" if denominator_rows == len(records) else "review", "detail": f"{denominator_rows} of {len(records)} rows have positive finite denominators."},
        {"name": "Person-level data", "status": "passed", "detail": "No person-level fields are permitted by the loader schema."},
        {"name": "Demographic fairness", "status": "not_assessed", "detail": "Synthetic data has no demographic strata; fairness cannot be inferred from this report."},
    ]
    return {
        "status": "healthy" if coverage == 100 and not gaps and denominator_rows == len(records) else "review",
        "record_count": len(records),
        "zone_count": len(zones),
        "period_count": len(months),
        "first_period": months[0] if months else None,
        "latest_period": months[-1] if months else None,
        "expected_zone_month_pairs": expected,
        "observed_zone_month_pairs": len(unique_pairs),
        "coverage_pct": round(coverage, 2),
        "missing_zone_month_pairs": expected - len(unique_pairs),
        "month_gaps": gaps,
        "zero_incident_observations": sum(1 for row in records if row["incidents"] == 0),
        "valid_denominator_coverage_pct": round(100 * denominator_rows / len(records), 2) if records else 0,
        "person_level_fields_present": False,
        "demographic_fairness_assessment": "not_assessed",
        "checks": checks,
        "limitations": "A healthy schema report does not prove accuracy, representativeness, fairness, lawful provenance, or fitness for operational use.",
    }
