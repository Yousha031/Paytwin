# Person 1 preparation status — 17 December 2026

Scope: setup and shared design before Module M01. M01 schema/migrations/seeds and
M02-M07 implementation have intentionally not started. The P1-A/P1-B/P1-C/P1-D
headings in the source plan describe later execution order; they are not evidence
that those modules are already complete.

## Completed locally

- Inspected base a6be3e291b5b7fd40b31b0b676fd3d057c71ac4d; recorded nine protected SHA-256 hashes.
- Prepared disposable source/build copy under scripts/integration/.baseline; npm ci
  and npm run build passed there with Node v25.8.1 / npm 11.11.0 / Vite 8.4.1.
- Original app has one observed URL path `/`; welcome/demo/roles are browser state,
  not URL routes. No root source, CSS, package, lockfile, README or historical docs changed.
- Browser baseline: launch; requester proposes but has no approve button; separate
  approver sees approve/reject and cannot submit; approval makes V02 current; buyer
  V01 reports revalidation and V02 confirms; audit updates; reset restores V01;
  rejection preserves V01; light/dark toggle and mobile role menu operate.
- Existing favicon.ico 404 recorded; no application runtime error observed.
- Screenshots retained locally in scripts/integration/output/playwright:
  welcome.png, requester-pending.png, buyer-stale-v01.png, mobile-buyer-dark.png,
  rejected-v02.png. Raw browser snapshots/console are in ignored .playwright-cli.
- Canonical OpenAPI 1.0.0, transition/permission semantics, fixture index and fictional
  alternative snapshots prepared. Contract validation and evidence/hash checks pass.
- Isolated Python FastAPI bootstrap and uv lockfile; exact-origin CORS; public health;
  readiness deliberately 503. Business routes are design-only and not stubbed as success.
- Backend/private and frontend/public config templates plus separate preview runbook.
- No Person 2-owned app files or legacy deployment configuration edited.

## External or teammate gates still pending

- Confirm actual submitted SHA and existing deployed URL/settings from submission records.
- Confirm Person 2 base/contract acknowledgement and handoff; companion/master plans
  are absent from this checkout. No teammate message has been sent or acknowledgement assumed.
- Contract Git commit SHA/publication and independent Person 2 worktree remain pending.
- Supabase project/public config and secure credentials must be placed in backend/.env;
  see configuration.md. No live Auth/read API can be claimed before M01/M02.
- Hosted backend preview, exact frontend preview origin, two seeded identities and
  public client handoff require the configured services and later modules.
- Early real AI response and verified-sender/controlled-inbox email smoke tests pending
  provider configuration and implementation. No messages sent; no delivery claim.
- Person 2 owns permitted usage/license evidence for all three UI libraries. No usage
  or permission claim is made by this backend preparation.
- Competition eligibility/organizer updates and original deployment visual comparison
  remain separate verification gates; local baseline is not proof of the submitted site.

## Reproduce checks

Run from repository root:

```powershell
uv sync --project backend --frozen
python scripts/integration/build_contract.py
uv run --project backend pytest backend/tests -q
python scripts/integration/verify_baseline.py
```

Capture a disposable baseline with `python scripts/integration/capture_baseline.py`.
Run npm ci/build only inside its printed directory. Do not reset or clean active
teammate files. Stop preview processes when verification ends. Future integration
must repeat protected hashes, old browser behavior and separate new app checks.

Technical reference used: [FastAPI CORS](https://fastapi.tiangolo.com/tutorial/cors/)
and [Supabase JWT guide](https://supabase.com/docs/guides/auth/jwts/).
