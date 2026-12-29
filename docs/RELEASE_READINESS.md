# Release-readiness checklist

## Current classification
**Demonstration only. Not approved for operational public-safety use.**

The bundled dataset is synthetic and the API is read-only. Software CI is not evidence of predictive accuracy, fairness, privacy, legal compliance, or operational fitness.

## Software verification
- [ ] Pull request reviewed and approved.
- [ ] Python unit/API tests pass.
- [ ] Python compilation passes.
- [ ] Ruff lint passes.
- [ ] Browser JavaScript syntax check passes.
- [ ] CodeQL completes and findings are triaged.
- [ ] Dependency audit completes and findings are triaged.
- [ ] Docker image build succeeds.
- [ ] Fresh-checkout startup and health endpoint verified.
- [ ] Target-host container behavior verified.
- [ ] OpenAPI contract matches runtime.
- [ ] Aggregate file-size, row-count, zone-count, history, numeric-format, and request query-size boundaries verified.
- [ ] API latency smoke benchmark passes its configured regression budget.
- [ ] Static semantic accessibility audit passes.
- [ ] Manual keyboard, focus, zoom, contrast, and assistive-technology review completed.
- [ ] Release notes and version metadata updated.

## Data and model governance
- [ ] Dataset owner, legal basis, purpose, method, and provenance documented.
- [ ] No person-level or prohibited fields.
- [ ] Geographic/temporal comparability and denominator sources reviewed.
- [ ] Missingness, reporting bias, and structural changes assessed.
- [ ] Privacy and re-identification review complete.
- [ ] Independent fairness and community-impact review complete.
- [ ] Forecast behavior independently evaluated on suitable data.
- [ ] Human oversight and prohibited-use controls approved.

## Hosted security and operations
- [ ] Identity and role authorization implemented and independently reviewed.
- [ ] Network access restricted; TLS and secure sessions configured.
- [ ] Secrets managed outside repository and image.
- [ ] Audit integrity, access, and retention requirements approved.
- [ ] Rate limits and resource budgets defined.
- [ ] Secure backup and tested recovery available where state exists.
- [ ] Monitoring, alerting, ownership, and on-call procedures defined.
- [ ] Incident response and vulnerability disclosure processes tested.
- [ ] Penetration test and remediation review complete.

## Explicit blockers
There is no authentication, role authorization, tenant separation, immutable audit log, shared rate limiting, external monitoring, database, formal privacy control, or independent field validation. Passing software checks does not remove these blockers.

Do not deploy this demonstration as an operational crime prediction or enforcement system.
