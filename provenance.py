"""Reproducible, privacy-preserving metadata for approved aggregate datasets."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

APPROVED_FIELDS = (
    "month",
    "zone_id",
    "zone_name",
    "incidents",
    "area_sq_km",
    "population_1000",
)
SCHEMA_VERSION = "zone-month-aggregate/v1"
BUNDLED_DEMO_PATH = Path(__file__).resolve().parent / "data" / "demo_aggregates.csv"


def build_dataset_provenance(source: str | Path, records: list[dict[str, Any]]) -> dict[str, Any]:
    """Return a stable file fingerprint and aggregate scope without exposing its path."""
    source_path = Path(source)
    digest = hashlib.sha256(source_path.read_bytes()).hexdigest()
    months = sorted({str(row["month"]) for row in records})
    zones = {str(row["zone_id"]) for row in records}
    is_demo = source_path.resolve() == BUNDLED_DEMO_PATH.resolve()

    return {
        "schema_version": SCHEMA_VERSION,
        "dataset_class": "synthetic_demo" if is_demo else "configured_aggregate_csv",
        "source_description": (
            "Bundled synthetic demonstration dataset"
            if is_demo
            else "Configured aggregate CSV; filesystem path withheld"
        ),
        "fingerprint": {"algorithm": "sha256", "value": digest},
        "file_size_bytes": source_path.stat().st_size,
        "observation_count": len(records),
        "zone_count": len(zones),
        "period": {
            "first": months[0] if months else None,
            "latest": months[-1] if months else None,
            "count": len(months),
        },
        "approved_fields": list(APPROVED_FIELDS),
        "path_disclosed": False,
        "limitations": (
            "A matching fingerprint supports file identity and reproducibility only. "
            "It does not prove lawful provenance, representativeness, privacy, accuracy, or fairness."
        ),
    }
