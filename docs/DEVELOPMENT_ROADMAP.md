# Development roadmap

## Scope
This project remains a synthetic-data, aggregate-only, read-only demonstration. It must not identify people, predict individual criminality, score suspects, target surveillance, or automate enforcement. Authentication, operational ingestion, and a database require a separately approved architecture.

## Prioritized opportunities
| ID | Area | Opportunity | Priority | Status |
|---|---|---|---|---|
| R01 | Quality | Restore recursive unittest discovery | P0 | Implemented |
| R02 | Observability | Generated request correlation IDs | P0 | Implemented |
| R03 | Observability | Structured route logs without query strings or payloads | P0 | Implemented |
| R04 | Governance | SHA-256 dataset fingerprint | P0 | Implemented |
| R05 | API | Read-only provenance endpoint | P0 | Implemented |
| R06 | Frontend | Dataset identity panel | P1 | Implemented |
| R07 | API governance | OpenAPI 3.1 contract | P1 | Implemented |
| R08 | Security | Threat model and residual-risk register | P1 | Implemented |
| R09 | Operations | Deployment and incident-response runbook | P1 | Implemented |
| R10 | Release | Explicit release-readiness gates | P1 | Implemented |
| R11 | CI security | Python dependency vulnerability audit | P1 | Implemented |
| R12 | CI security | CodeQL for Python and browser JavaScript | P1 | Implemented |
| R13 | Dependency hygiene | Scheduled Dependabot updates for Python and Actions | P1 | Implemented |
| R14 | Data engineering | Dataset validation CLI with JSON output and automation-friendly exit codes | P1 | Implemented |
| R15 | Data contracts | Versioned machine-readable aggregate CSV schema and runtime compatibility checks | P1 | Implemented |
| R16 | Testing | Mutation-oriented CSV validation and resource-limit regression tests | P1 | Implemented |
| R17 | Testing | Static semantic/accessibility audit; browser and keyboard testing remain open | P1 | Partially implemented |
| R18 | Performance | Repeatable in-process API latency and response-size smoke benchmark | P2 | Implemented |
| R19 | Reliability | Dataset and API query resource budgets | P2 | Implemented |
| R20 | Deployment | Image provenance and SBOM generation | P2 | Planned |
| R21 | Operations | External metrics and alerting after host selection | P2 | Gated |
| R22 | Security | Managed identity and role permissions | P2 | Gated |
| R23 | Data platform | Database and migration strategy if persistence is approved | P2 | Gated |
| R24 | Privacy | Cell suppression or formal privacy review for non-synthetic data | P2 | Gated |

## Definition of done
A milestone is complete only when integrated, tested, documented, separately committed, and remotely verified. CI success is not evidence of accuracy, fairness, privacy, legality, or operational fitness.

## Sequence
1. Close traceability, provenance, and test-discovery work.
2. Complete API governance, documentation, and CI security.
3. Resolve all test/build/security findings on the development PR.
4. Deliver CLI, data contracts, accessibility, and benchmarks as separate milestones.
5. Keep operational ingestion, database, authentication, and public deployment gated on independent approval.
