"""Validate an approved aggregate CSV and report reproducible dataset metadata."""
from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from analytics import build_quality_report
from app import DATA_PATH, DatasetError, load_data
from provenance import build_dataset_provenance


def build_report(source: Path) -> dict:
    """Load and validate a dataset, returning its quality and provenance summary."""
    records = load_data(source)
    provenance = build_dataset_provenance(source, records)
    quality = build_quality_report(records)
    return {
        "status": "valid" if quality["status"] == "healthy" else "review",
        "dataset": {
            "class": provenance["dataset_class"],
            "schema_version": provenance["schema_version"],
            "fingerprint": provenance["fingerprint"],
            "file_size_bytes": provenance["file_size_bytes"],
            "observation_count": provenance["observation_count"],
            "zone_count": provenance["zone_count"],
            "period": provenance["period"],
            "approved_fields": provenance["approved_fields"],
            "path_disclosed": False,
        },
        "quality": {
            "status": quality["status"],
            "coverage_pct": quality["coverage_pct"],
            "missing_zone_month_pairs": quality["missing_zone_month_pairs"],
            "month_gaps": quality["month_gaps"],
            "checks": quality["checks"],
            "limitations": quality["limitations"],
        },
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Validate a complete zone-month aggregate CSV. "
            "The validator rejects person-level fields and does not expose source paths."
        )
    )
    parser.add_argument(
        "dataset",
        nargs="?",
        type=Path,
        default=DATA_PATH,
        help="Aggregate CSV to validate (default: configured dataset).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit the complete machine-readable validation report as JSON.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI; return 0 for valid, 1 for review, and 2 for invalid input."""
    args = _parser().parse_args(argv)
    try:
        report = build_report(args.dataset)
    except (DatasetError, OSError) as exc:
        error = {"status": "invalid", "error": str(exc)}
        if args.json:
            print(json.dumps(error, sort_keys=True))
        else:
            print(f"Dataset invalid: {exc}")
        return 2

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        dataset = report["dataset"]
        period = dataset["period"]
        print(f"Dataset status: {report['status']}")
        print(f"Dataset class: {dataset['class']}")
        print(f"Schema: {dataset['schema_version']}")
        print(f"Observations: {dataset['observation_count']}")
        print(f"Zones: {dataset['zone_count']}")
        print(f"Period: {period['first']} through {period['latest']}")
        print(f"Coverage: {report['quality']['coverage_pct']:.2f}%")
        print(f"SHA-256: {dataset['fingerprint']['value']}")
        print("Source path disclosed: no")

    return 0 if report["status"] == "valid" else 1


if __name__ == "__main__":
    raise SystemExit(main())
