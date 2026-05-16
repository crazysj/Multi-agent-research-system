# Security Policy

## Supported Versions

This MVP tracks the current `main` branch only.

## Reporting a Vulnerability

Do not open a public issue for suspected credential leaks or exploitable vulnerabilities. Report privately to the repository owner.

## Baseline Security Controls

- No real secrets are committed; `.env` is ignored.
- Production settings refuse placeholder `SECRET_KEY`, wildcard hosts, and `DEBUG=true`.
- Security headers, secure cookies, and HSTS are enabled in `config.settings.production`.
- Dependabot monitors Python, Docker, and GitHub Actions dependencies.
- CI runs tests, Ruff, `pip-audit`, and Bandit.

