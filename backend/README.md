# PAYTWIN backend

Start with the [local integration guide](../docs/build-phase/integration/local-review.md).
Run `uv run --project backend --frozen backend/local.py review` from the repository
root for a temporary workspace, or use `start` with the configured shared project.
The launcher starts both FastAPI and Vite. The standalone commands below are for
backend development.

## Module 7

See [notification setup](../docs/build-phase/backend/module-07.md) for the dedicated
Brevo API worker, delivery states and in-app API. Starting the worker sends due mail.

## Module 3

The instruction registry provides strict field validation, canonical fingerprints,
read-only previews, masked history and full version detail reads. See
[M03 handoff](../docs/build-phase/backend/module-03.md) and contracts/v1/openapi.json
for request and response schemas. Run database.py migrate with the owner connection
to apply migration 002. Existing stored versions receive a reviewed_details backfill.
New snapshots preserve reviewed and normalized values independently.
The internal snapshot writer will be used by M05. No public create/edit version
endpoint or approval logic is exposed in M03.

## Module 2

Use SUPABASE_URL and the publishable key in the Supabase client. Person 2 signs
in with signInWithPassword and passes the access token as a Bearer credential.
Keep passwords out of API requests to FastAPI. On 401 clear stale state and return
to login, then reload details without replaying actions. On 403 show access denied.
Logout clears session and workspace caches. Use separate browser profiles.
No MFA challenge is required. Public signup and password recovery UI are out of
scope. Provider recovery may still be available.

FastAPI checks ES256 signatures, issuer, audience, expiry and active membership.
GET /me, /relationships and /relationships/{id} are live. Actions remain empty
until the workflow modules ship. GET /ready probes the DB role and signing keys.
APP_DATABASE_URL is the TLS connection for a restricted LOGIN role with membership
in paytwin_app. Keep DATABASE_URL for migration and provisioning only.

On a dedicated demo project, configure the two emails and demo flags below.
From the repository root run `uv run --project backend --frozen python backend/demo_auth.py`
for existing confirmed users. Add `--create` to provision missing accounts using
SUPABASE_SERVICE_ROLE_KEY. The interactive script prompts for separate demo passwords,
checks both sign-ins, seeds memberships, verifies reads and closes its sessions.
Use a password manager for handoff. Never use mailbox passwords.

Set PAYTWIN_AUTH_TEST_PORT to a disposable seeded local M01 cluster to run the
isolation test. The separate migration test requires an empty cluster.

## Module 1

Use a dedicated Supabase demo project. Set DATABASE_URL in backend/.env to the
owner connection URI with TLS. The migration needs schema and role creation rights,
access to auth.users and the standard anon and authenticated roles. Keep paytwin
outside exposed API schemas. Reserve paytwin_app for a restricted backend login.
The migration owner must never serve application requests.

Set DEMO_EXPORTER_EMAIL and DEMO_BUYER_EMAIL to two distinct existing Auth users.
Set APP_ENV=demo and DEMO_ENVIRONMENT=true only for this dedicated project.
Run from the repository root using the installed backend environment.

```powershell
uv run --project backend --frozen python backend/database.py migrate
uv run --project backend --frozen python backend/database.py seed
```

Migration replay checks the recorded checksum. Seed replay preserves existing
progress. The initial seed marks an empty business database as demo. To replace
all business history during a coordinated demo reset, use the seed command with
`reset --confirm-reset` in place of `seed`. This preserves Auth accounts and
requires the original demo marker, organizations, relationship and memberships.
No reset endpoint exists. The two initial decisions are recorded as audit events
because the initial agreement has no preceding change request.

For integration tests set PAYTWIN_TEST_PORT to the port of an empty disposable
local PostgreSQL cluster with a postgres administrator and run the tests below.
The test creates placeholder Supabase roles and auth.users inside a rolled-back
transaction. Leave the variable unset for offline tests.

From the repository root:

```powershell
if (!(Test-Path backend/.env)) { Copy-Item backend/.env.example backend/.env }
uv sync --project backend --frozen
uv run --project backend uvicorn app.main:app --app-dir backend --port 8000
```

Fill backend/.env using docs/build-phase/integration/configuration.md. The file is
ignored. /health is liveness. /ready returns 503 on unavailable dependencies.
The served /openapi.json is the full design contract, not a list of live endpoints.

Checks from repository root:

```powershell
python scripts/integration/build_contract.py
uv run --project backend pytest backend/tests -q
python scripts/integration/verify_baseline.py
```

Person 1 owns backend/contracts/deploy/integration. Person 2 exclusively owns
apps/workspace. Do not modify root source, lockfiles, README or historical docs.
