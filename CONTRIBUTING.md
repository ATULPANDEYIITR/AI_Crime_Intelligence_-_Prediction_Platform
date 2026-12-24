# Contributing

## Development

Requirements: Python 3.11 or newer. Node.js 18+ is optional for the frontend syntax check. Docker is optional.

Run the server:

    python app.py

Run the checks:

    python -m unittest discover -v
    python -m compileall -q app.py tests
    node --check static/app.js

## Change expectations

- Keep work within aggregate spatiotemporal analysis, explainable forecasting, hotspot review, accessibility, security, and non-punitive planning.
- Add regression tests for analytics and validation changes.
- Document assumptions and limitations. Do not call a relative index a probability or claim model accuracy without independent evaluation.
- Do not add individual profiling, suspect lists, surveillance targeting, automated enforcement, or discriminatory decision features.
- Use synthetic, non-identifying test data. Never commit operational incident records, credentials, or personal data.
- Keep API routes read-only unless a separately reviewed requirement justifies a secure write workflow.
- Preserve the existing license and avoid paid runtime dependencies without explicit project authorization.

## Pull requests

Describe the problem, approach, tests, security implications, and data assumptions. Include UI screenshots where useful. Update README, CHANGELOG, PLAN, and PROGRESS as relevant.
