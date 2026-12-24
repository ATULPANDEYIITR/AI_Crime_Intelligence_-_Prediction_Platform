# Progress log

## Status — 2026-12-24

### Repository baseline and access
- Repository: ATULPANDEYIITR/AI_Crime_Intelligence_-_Prediction_Platform
- Default branch: main
- Original head: 5e10513ac057e2fbca57ab44b5e60519b562c962 (Initial commit)
- Original tree contained one 136-byte README.md; no app, tests, docs, workflows, issues, or PRs were found.
- Connected GitHub account has admin, maintain, and push permissions.
- Branch metadata reported main as unprotected. Branch-protection detail returned 403 through the integration, so ruleset details could not be fully inspected.
- Original commit preserved on backup-before-agent. The available connector supports branch creation but not tag-ref creation, so the requested backup tag could not be created.
- Initial local git clone was blocked because this execution environment could not resolve github.com. Repository writes use the connected GitHub Git Data API.

### Previous CI findings
- Workflow run 51501764684: Docker image build passed. Lint and test job failed at Ruff import-order check in tests/test_app.py; unit tests were skipped in that run.
- The failure was isolated to import formatting. The test suite was not reported as failing.
- Node 20 deprecation warnings identified old GitHub Action major versions; CI actions are updated to v7 / Node 24-compatible releases.

### Advanced milestone
- [x] Added modular aggregate analytics and rolling-origin baseline evaluation.
- [x] Compared last-observation, trailing-three-month mean, and trend-adjusted mean baselines.
- [x] Added MAE, RMSE, WAPE and signed-bias metrics.
- [x] Added auto-selection by lowest WAPE and error-informed planning ranges.
- [x] Added rolling-three/six-month summaries, latest population-normalized rate and top-three concentration.
- [x] Added data-quality reporting and explicit demographic fairness status of not assessed.
- [x] Added monthly, zone and forecast CSV export with formula-prefix neutralization.
- [x] Added seven-view dashboard updates for Analytics lab and Data quality.
- [x] Added consecutive-month data validation and advanced regression tests.
- [x] Updated documentation and CI action versions.
- [x] Connected new analytics routes and CSV response handling to the WSGI application entry point.

### Decisions
- Keep scope to aggregate spatiotemporal analytics and non-punitive service planning.
- Use synthetic monthly zone aggregates only; no personal data or real incident records are included.
- Treat the 0–100 index as a relative ranking aid, not probability or a validated prediction.
- Select from transparent baselines using rolling-origin WAPE, not an unvalidated opaque ML model.
- Treat forecast ranges as empirical planning envelopes, not calibrated intervals.
- Demographic fairness is not assessed because the dataset has no demographic strata.
- Do not change repository visibility, license, or add paid services.

### Verification pending
- [ ] Confirm the latest GitHub Actions lint/test and container jobs pass after the API integration fix.
- [ ] If CI exposes further failures, fix and rerun before marking checks complete.
- [ ] Verify browser behavior in a real browser.
- [ ] Fresh clone from this execution environment remains blocked by DNS/network restrictions.
- [ ] Create backup-before-agent tag if tag-ref creation becomes available.
- [ ] Complete authentication, authorization, audit, monitoring, privacy, data governance, and independent validation before operational use.
- [ ] No live production URL is configured or deployed.
