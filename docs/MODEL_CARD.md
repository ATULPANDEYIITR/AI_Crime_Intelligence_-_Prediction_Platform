# Model and analytics card

## System

AI Crime Intelligence & Prediction Platform — demonstration analytics v1.0.0.

## Intended use

- Demonstrate analysis of monthly incident counts aggregated by synthetic zone.
- Surface relative area-level trends for analyst review.
- Produce a transparent short-horizon aggregate baseline for scenario planning.
- Explore proportional allocation of generic, non-punitive support-planning units.

## Out of scope

The system must not predict whether a person will commit a crime, score suspects or individuals, target surveillance, automate enforcement, make decisions about protected groups, or make causal claims about crime patterns or intervention outcomes.

## Data

The bundled file contains 84 synthetic observations: seven fictional zones over twelve monthly periods, from December 2025 through November 2026. Counts, names, population, and area are fabricated. No real case records, names, identifiers, addresses, or live feeds are included.

## Relative index

For each zone, calculate the recent three-month average and preceding three-month average. Normalize recent volume by the largest recent average in the dataset. Bound percentage change to -50% through +50%.

    volume = zone recent average / highest zone recent average
    trend = (bounded percentage change + 50) / 100
    index = round(100 * (0.70 * volume + 0.30 * trend))

The index is a within-dataset relative ranking aid, not a probability, confidence estimate, or prediction of an individual's behaviour. Priority labels are presentation bands only: High at 70+, Moderate at 40+, otherwise Low.

## Baseline forecast

The forecast begins with the latest three-month average and adds the per-month difference between recent and preceding three-month averages divided by three. The same increment is extended across a 1–6 month horizon, with counts floored at zero. A simple variability buffer creates illustrative bounds. They are not calibrated prediction intervals.

## Resource scenario

Generic units are allocated in proportion to recent three-month aggregate counts and rounded with the largest-remainder method. The sum equals the requested total. The output is not an operational deployment instruction.

## Limitations

- Synthetic observations have no empirical relationship to real crime activity.
- No external validation, accuracy, calibration, fairness, or causal evaluation exists.
- Reporting behaviour, seasonal effects, interventions, policy changes, and structural breaks are not modeled.
- Real-world zone comparisons depend on data quality, denominator quality, reporting consistency, and geographic alignment.
- Heuristic forecast bounds are not formal statistical intervals.
- Any future operational data may reproduce biases in recording and reporting.

## Oversight

Use only approved aggregated data. Review missingness, reporting practice, boundary changes, local context, community input, and equity impacts. Do not use the output as the sole basis for decisions. Software tests do not establish predictive accuracy, fairness, or operational suitability.
