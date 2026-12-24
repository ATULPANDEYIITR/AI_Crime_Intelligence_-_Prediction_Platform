# Project plan and definition of done

## Purpose

Build a privacy-first tool for spatiotemporal analysis of aggregate incident records, transparent area-level trend review, baseline forecasting, and non-punitive resource-planning scenarios. The project must not create person-level predictions, suspect scores, or automated enforcement recommendations.

## Definition of done

### Product foundation
- [x] Document intended scope and explicit use boundaries.
- [x] Build responsive overview, hotspot, forecast, planning, and methodology views.
- [x] Include synthetic zone-month demonstration observations.
- [x] Provide a same-origin read-only JSON API.

### Analytics and data quality
- [x] Validate required schema, numeric bounds, duplicate keys, stable metadata, and complete zone-month coverage.
- [x] Calculate a transparent relative area index.
- [x] Provide a bounded 1–6 month baseline forecast.
- [x] Ensure deterministic allocation sums exactly to requested planning units.
- [x] Test analytics, query validation, and HTTP status behaviour.

### Security, accessibility, and operations
- [x] Restrict API methods and bound query inputs.
- [x] Add browser security headers and same-origin assets.
- [x] Include semantic navigation, form labels, focus states, live messages, and reduced-motion styles.
- [x] Add CI lint/test/syntax/build checks.
- [x] Add non-root container packaging and health checks.
- [x] Document setup, API, configuration, architecture, data, limitations, and troubleshooting.
- [ ] Add authentication, authorization, audit trails, monitoring, retention, and approved data governance before operational deployment.
- [ ] Complete independent privacy, legal, model-risk, fairness, and community impact review.
- [ ] Verify fresh clone, container runtime, and deployment after network/runtime access is available.

## Prioritized milestones

1. Safe foundation and preservation of the initial repository state.
2. Validated aggregate data, transparent index, baseline forecast, planning algorithm, and tests.
3. Responsive dashboard, accessible navigation, charts, zone review, and planning controls.
4. API hardening, Docker, CI, documentation, and governance guardrails.
5. Operational readiness only after approved identity, monitoring, auditing, data governance, and independent review.

## Decisions

- Synthetic, aggregated observations avoid personal data and provide a reproducible demo.
- A weighted relative index is used instead of an unvalidated probability model.
- An explainable baseline is used instead of claiming unverified machine-learning performance.
- Generic support-planning units are used instead of enforcement deployment recommendations.
- No paid runtime service, external browser dependency, unrelated feature, or new license is introduced.

## Release gate

This version is a software demonstration only. Operational use remains blocked until the final milestone review gates are satisfied. Passing software tests does not establish accuracy, fairness, causality, or suitability for enforcement.
