# Security and privacy threat model

## System boundary
A local-first demonstration for synthetic zone-month aggregate analysis. The browser calls a read-only Python WSGI API. A validated CSV is loaded at startup and analytics are calculated in memory. The product must not identify people, predict individual criminality, create suspect scores, target surveillance, or automate enforcement.

## Assets and trust boundaries
- Aggregate CSV: integrity, schema, provenance, and confidentiality when non-synthetic data is used.
- Analytics: correct interpretation; no unsupported probability or causal claims.
- API: bounded read-only responses; no filesystem path or internal exception leakage.
- Request logs: traceability without query strings or payload capture.
- Container and CI: least privilege, reproducible builds, and dependency hygiene.
- Trust boundaries: browser-to-WSGI, filesystem-to-loader, app-to-logs, GitHub Actions-to-repository, and operator-to-host.

## Threats and controls
| Threat | Current mitigation | Residual risk |
|---|---|---|
| Malformed/tampered CSV | Exact headers, numeric bounds, uniqueness, stable metadata, complete panels, consecutive periods | Schema health does not prove truth or lawful collection |
| API abuse | GET-only routes, bounded query inputs, query-field count limit | No identity layer or shared rate limiter |
| Information disclosure | Generic API errors, provenance withholds paths, access logs omit query/body | Host and reverse-proxy logs need separate access controls |
| Log injection | Server-generated request ID, bounded method, route labels | Reverse-proxy logging is outside this app |
| Spreadsheet formula execution | CSV export neutralizes formula prefixes | Consumers must still handle files safely |
| Browser injection/framing | Same-origin assets, CSP, frame denial, output escaping | CSP permits inline styles for chart widths |
| Supply-chain compromise | Dependency audit, CodeQL, Dependabot, reviewable CI | Actions and package registries remain external inputs |
| Container compromise | Non-root, dropped capabilities, read-only FS, no-new-privileges, loopback bind | Host kernel and Docker daemon are out of scope |
| Aggregate inference | Synthetic bundled data and strict exclusion of person-level fields | Aggregates are not automatically anonymous; no suppression or formal privacy method exists |
| Misuse/automation bias | Model card, UI guardrails, non-punitive language, no enforcement API | Downstream repurposing cannot be controlled by code alone |

## Security decisions
- Keep default deployment loopback-bound and API read-only.
- Do not accept names, identifiers, addresses, narratives, device identifiers, or protected-attribute features.
- Do not describe the relative index as probability or forecasts as calibrated prediction intervals.
- Do not log query strings or request payloads.
- Treat SHA-256 as file identity, not proof of lawful provenance or a digital signature.
- Do not bolt authentication or a database onto the local demo; hosted operational use needs a separately reviewed design.

## Known release blockers
No authentication, role authorization, tenant isolation, shared rate limiting, immutable audit trail, retention/deletion workflow, encrypted data store, formal privacy protection, external alerting, or independent field validation exists. There is no database or database backup/migration subsystem.

Before operational data is considered, require documented ownership/legal basis, privacy and re-identification review, fairness and community impact review, least-privilege identity, immutable audit, retention, monitoring, recovery, incident response, and independent security assessment.

## Reporting
Do not place exploit details, credentials, personal data, or incident records in public issues. Use private vulnerability reporting or Security Advisories where enabled.
