# Security policy

## Supported scope

This repository provides a demonstration application with a read-only API and synthetic area-level records. It is not approved for operational public-safety decisions or person-level analysis.

## Reporting a vulnerability

Do not publish exploitable details in a public issue. Use GitHub private vulnerability reporting or Security Advisories when enabled. If private reporting is unavailable, contact repository maintainers through a private channel before sharing technical details. Do not include personal data, incident reports, credentials, or sensitive operational information in a report.

## Controls in this version

- API accepts GET requests only.
- Query values are bounded whole numbers and repeated values are rejected.
- CSV loading validates exact schema, numeric ranges, duplicate zone-month keys, stable metadata, and complete periods.
- Unexpected server errors are logged; API responses do not return internal exception details.
- Browser responses include Content Security Policy, X-Content-Type-Options, Referrer-Policy, Permissions-Policy, and X-Frame-Options.
- Scripts and assets are same-origin. Inline style attributes are used for bounded numeric chart widths; inline scripts are not allowed.
- No credentials, tokens, or personal records are required.
- Container runs as a non-root user, drops Linux capabilities, and uses a read-only root filesystem.

## Before operational deployment

Implement and independently review authentication, authorization, network restrictions, audit logging, retention/deletion controls, secure backups, monitoring, dependency/image scanning, incident response, privacy review, and approved data governance. Operational data must not be exposed publicly.

## Data safety boundary

Do not supply names, personal identifiers, addresses, device identifiers, narrative case details, protected attributes, or person-level behavioural features. Do not use this application for suspect scoring, individual criminality prediction, surveillance targeting, or automated enforcement.
