# Data dictionary

## Demonstration CSV

Path: data/demo_aggregates.csv  
Grain: one synthetic zone per month.

| Field | Type | Rule |
|---|---|---|
| month | YYYY-MM string | Calendar month for the observation. |
| zone_id | String | Stable fictional zone key. |
| zone_name | String | Fictional zone label, stable within a zone. |
| incidents | Integer | Non-negative monthly aggregate count. |
| area_sq_km | Float | Positive finite fictional zone area. |
| population_1000 | Float | Positive finite population estimate in thousands. |

## Validation

- Exact set of approved columns is required.
- Month must use YYYY-MM and be a valid month.
- Counts are non-negative integers.
- Area and population are positive and finite.
- Every month/zone pair is unique.
- Zone name, area, and population remain stable.
- Every zone appears in every period.
- At least six complete monthly periods are required.

## Derived fields

- recent_3_months: sum of counts in the latest three months.
- recent_monthly_average: mean count over the latest three months.
- change_pct: change between recent and prior three-month averages.
- rate_per_1000: recent monthly average divided by population in thousands.
- risk_index: relative 0–100 weighted volume/trend index, not probability.
- priority: display band derived from the relative index.

## Future operational data

Any future dataset requires documented lawful provenance, approved purpose, geographic/time alignment, completeness review, aggregation/privacy assessment, retention rules, and accountable ownership. Do not add case narratives or person-identifying fields to this application.
