# Security Policy

## Supported versions

PITWALL is pre-1.0. Security fixes are made on `main` and included in the next release.

## Reporting a vulnerability

Please **do not** open a public issue for security problems. Report them privately via
[GitHub private vulnerability reporting](https://github.com/ShanMohr/pitwall/security/advisories/new).
Include steps to reproduce and the impact you expect. You should receive an
acknowledgement within 7 days.

## Design notes relevant to security

- The public API is **read-only** (`GET` only) and has no user accounts.
- PITWALL never stores, logs or transmits F1TV credentials. In local F1TV mode, FastF1
  reads `F1_USERNAME`/`F1_PASSWORD` from the environment and sends them only to Formula 1.
  The app refuses to start in F1TV mode when `PITWALL_PUBLIC_DEPLOYMENT=true`.
- Secrets belong in environment variables or the hosting provider's secret store, never
  in the repository. `.env` files are git-ignored. Only `.env.example` is committed.
- CORS is restricted to configured origins (`PITWALL_CORS_ORIGINS`).
- Dependencies are monitored with Dependabot.
