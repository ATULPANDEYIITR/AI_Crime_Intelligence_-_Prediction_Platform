# Project plan and definition of done

## Purpose

Build a privacy-first tool for spatiotemporal analysis of aggregate incident records, transparent area-level trend review, baseline forecasting, and non-punitive resource-planning scenarios. The project must not create person-level predictions, suspect scores, or automated enforcement recommendations.

## Definition of done

### Product foundation
- [x] Document intended scope and explicit use boundaries.
- [x] Build responsive overview, hotspot, forecast, planning, methodology, analytics, and quality views.
- [x] Include synthetic zone-month demonstration observations.
- [x] Provide same-origin read-only JSON and CSV reporting.

### Analytics and data quality
- [x] Validate schema, numeric bounds, duplicate keys, stable metadata, complete panels, and consecutive periods.
- [x] Calculate a transparent relative area-level index.
- [x] Compare three forecasting baselines using expanding-window holdouts.
- [x] Report MAE, RMSE, WAPE and signed bias.
- [x] Select a baseline by historical WAPE with MAE tie-breaking.
- [x] Derive clearly labeled planning ranges from historical errors.
- [x] Provide rolling indicators, denominator-normalized rates, and concentration metrics.
- [x] Ensure resource allocation sums exactly to requested planning units.
- [x] Add CSV exports and formula-injection mitigation.
- [x] Test analytics, query validation, data integrity, export and HTTP status behaviour.
- [x] Explicitly report demographic fairness as not assessed.

### Security, accessibility, and operations
- [x] Restrict API methods and bound query inputs.
- [x] Add browser security headers and same-origin assets.
- [x] Include semantic navigation, form labels, focus states, live messages, and reduced-motion styles.
- [x] Add CI lint/test/syntax/build checks and update workflow runtimes.
- [x] Add non-root container packaging and health checks.
- [x] Document setup, API, configuration, architecture, data, methodology, limitations, and troubleshooting.
- [ ] Confirm the latest GitHub Actions lint/test and container jobs pass.
- [ ] Verify fresh checkout and container runtime end to end.
- [ ] Add authentication, authorization, audit trails, monitoring, retention, and approved data governance before any operational deployment.
- [ ] Complete independent privacy, legal, model-risk, fairness, and community impact review.

## Prioritized milestones

1. Safe foundation and preservation of the initial repository state.
2. Validated aggregate data and transparent relative metrics.
3. Backtested baseline selection and error-aware planning forecasts.
4. Advanced analytics and data-quality workbench with aggregate exports.
5. CI verification and container validation.
6. Operational readiness only after approved identity, monitoring, auditing, data governance and independent review.

## Decisions

- Synthetic, aggregated observations avoid personal data and provide a reproducible demo.
- A weighted relative index is used instead of an unvalidated probability model.
- The forecast compares simple baselines rather than claiming unverified machine-learning performance.
- Automatic selection uses rolling-origin WAPE and displays its limitations.
- Planning envelopes are not called calibrated prediction intervals.
- Generic support-planning units are used instead of enforcement deployment recommendations.
- No paid runtime service, external browser dependency, unrelated feature, or new license is introduced.

## Release gate

This version is a software demonstration only. Operational use remains blocked until the final milestone review gates are satisfied. Passing software tests does not establish accuracy, fairness, causality, or suitability for enforcement.
