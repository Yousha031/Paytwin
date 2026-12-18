# Separate preview deployment

The legacy root deployment must remain unchanged. No root package/config changes.

Backend: Python 3.12+, repository root as build context, install with
`uv sync --project backend --frozen --no-dev`. Start from repository root with
`uv run --project backend uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000`.
Set the host's assigned port explicitly if different. Liveness: `/health`.
Readiness: `/ready` deliberately returns 503 until database and Auth modules exist.
Do not route production business traffic to this bootstrap.

Frontend (Person 2): separate preview project, root `apps/workspace`, its own
install/build command and lockfile. It has not been created by Person 1.
Use hash routing or explicitly configure the preview host's SPA fallback.

Populate backend/.env locally or equivalent host secret settings. Public client
configuration goes into the Person 2 app, using deploy/.env.example as a template.
Allow only the exact preview origin in backend CORS_ORIGINS; no wildcard.
Keep Supabase service-role, database, AI and email credentials backend-only.

External deployment, Auth provisioning, sender verification, AI request and inbox
receipt remain pending until credentials, recipients and provider access exist.
Rollback disables only the new preview. Never reset shared data or edit legacy hosting.
