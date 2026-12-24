# Model and analytics card

## System

AI Crime Intelligence & Prediction Platform — aggregate analytics demonstration, advanced baseline workbench.

## Intended use

- Demonstrate monthly incident analysis using synthetic zone-level aggregates.
- Surface descriptive area-level trends for human review.
- Compare transparent baseline forecasts with expanding-window historical holdouts.
- Produce aggregate planning ranges and non-punitive support-planning scenarios.

## Out of scope

The system must not predict whether a person will commit a crime, score suspects or individuals, target surveillance, automate enforcement, make decisions about protected groups, or make causal claims about crime patterns or intervention outcomes.

## Data

The bundled file contains 84 synthetic observations: seven fictional zones over twelve monthly periods, from December 2025 through November 2026. Counts, zone labels, population and area are fabricated. No real case records, names, identifiers, addresses, demographic strata, or live feeds are included.

## Relative zone index

For each zone, calculate the recent three-month average and preceding three-month average. Normalize recent volume by the largest recent average in the sample. Bound percentage change to -50% through +50%.

    volume = zone recent average / largest zone recent average
    trend = (bounded percentage change + 50) / 100
    index = round(100 * (0.70 * volume + 0.30 * trend))

The index is an within-sample relative ranking aid, not a probability, confidence estimate, causal explanation, or prediction of individual behaviour. Priority labels are presentation bands only: High at 70+, Moderate at 40+, otherwise Low.

## Baseline model comparison

Three baseline methods are compared:

1. Last observation: repeats the latest available monthly aggregate.
2. Trailing three-month mean: repeats the mean of the latest three monthly aggregates.
3. Trend-adjusted mean: latest three-month mean plus the per-month difference from the preceding three-month mean.

The evaluation uses an expanding-window, one-month-ahead rolling-origin procedure. It uses at least six initial months and evaluates each later month using only observations available before that month. Automatic selection minimizes WAPE; MAE breaks ties. Reported metrics include MAE, RMSE, WAPE and signed bias.

The supplied 12-month synthetic data yields six one-step test windows. These are very small sample diagnostics. Selecting a model using this same short history does not establish that the selected baseline will generalize.

## Forecast planning range

The selected baseline is extended up to six months. The planning margin uses the 80th percentile of historical one-step absolute errors multiplied by the square root of the forecast horizon. If no backtest windows are available, the latest-three-month population standard deviation is used.

These ranges are not calibrated prediction intervals, probability statements, confidence intervals, causal estimates, or individual-level forecasts. Future structural breaks, seasonality, reporting changes, interventions, exposure changes, and geographic changes are not modeled.

## Rates and concentration

The latest-period rate per 1,000 is total observed aggregate count divided by summed population denominators expressed in thousands. Top-three concentration is the count share in the three highest-count zones in the latest period. These descriptive metrics depend on the quality and comparability of denominators and geography. They do not identify causes or justify enforcement action.

## Data quality and fairness

The quality endpoint checks the approved schema, unique zone-month keys, complete panel, monthly continuity, valid denominators, and absence of person-level fields. The strict loader rejects data that fail these checks.

Demographic fairness is explicitly reported as not assessed: the bundled data contains no demographic strata. Schema health and aggregate-only structure do not prove fairness, privacy, representativeness, lawful provenance, or absence of disparate impact.

## Resource scenario

Generic planning units are allocated in proportion to recent three-month aggregate counts and rounded with the largest-remainder method. The sum equals the requested total. The output is a non-punitive scenario for discussion, not an operational deployment instruction.

## Limitations and oversight

- Synthetic observations have no empirical relationship to real crime activity.
- No external validation, calibration, fairness, causal, or operational evaluation exists.
- Reporting behaviour, seasonal effects, interventions, policy changes, and structural breaks are not modeled.
- Backtest sample size is small and can produce unstable rankings and error estimates.
- Heuristic error envelopes are not formal statistical intervals.
- Any future operational data may reproduce biases in recording, reporting, denominator quality, and geographic coverage.

Use only approved aggregated data. Review missingness, reporting practice, boundary changes, local context, community input, and equity impacts. Do not use output as the sole basis for decisions. Software tests do not establish predictive accuracy, fairness, or operational suitability.
