# Configuration locations

## Backend secrets and URLs

The local file is **backend/.env**, copied from **backend/.env.example**.
It is ignored by Git. Put values here; do not put secret keys in chat or public docs.

| Variable | Value to supply |
|---|---|
| SUPABASE_URL | Supabase Project URL, such as https://your-project.supabase.co |
| SUPABASE_PUBLISHABLE_KEY | Project publishable key (or legacy anon key) |
| SUPABASE_SERVICE_ROLE_KEY | Backend-only project service-role key |
| DATABASE_URL | Supabase PostgreSQL connection URI; keep password encoded |
| AI_API_BASE_URL | Groq endpoint https://api.groq.com/openai/v1 |
| AI_API_KEY | Backend-only Groq API key |
| AI_MODEL | openai/gpt-oss-120b |
| APP_DATABASE_URL | Restricted runtime PostgreSQL URI with paytwin_app membership |
| EMAIL_PROVIDER | brevo |
| BREVO_API_KEY | Backend secret with transactional email send access |
| EMAIL_FROM | Verified Brevo sender address |
| DEMO_EXPORTER_EMAIL | Controlled Exporter account/inbox |
| DEMO_BUYER_EMAIL | Separate controlled Buyer account/inbox |
| WORKSPACE_ORIGIN | New workspace's exact preview origin, or http://localhost:5174 locally |
| CORS_ORIGINS | JSON array of approved frontend origins, e.g. ["http://localhost:5174"] |
| DEMO_ENVIRONMENT | Keep false until a dedicated disposable demo database is verified |

Environment loading uses backend/.env even when started from the repository root.
M02 uses SUPABASE_URL for ES256 verification and APP_DATABASE_URL for business reads.
See backend/README.md for interactive demo provisioning and verification.
Hosted secrets belong in the backend host's environment settings, never frontend vars.

## Public frontend handoff

**deploy/.env.example** lists the public handoff fields. Once Person 2 creates the
independent app, its local file is **apps/workspace/.env.local**:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=your-public-key
VITE_USE_MOCKS=false
```

Person 2 must add its scoped ignore rules. Never copy service-role/database/AI/email
keys to this file. Production mock rejection is a Person 2 release gate.

## Baseline metadata

Copy **deploy/.env.example** to ignored **deploy/.env.local** if recording local URLs.
Fill LEGACY_DEPLOYMENT_URL with the submitted site URL, SUBMITTED_COMMIT_SHA with the
actual submission record's SHA, and WORKSPACE_PREVIEW_URL with the separate new app
URL. These entries do not automatically verify deployment settings or submission status.

## After values are supplied

Person 1 must still verify provider access and origin settings, provision the two Auth
accounts securely, apply M01 migrations/seed, implement M02 token verification, then
test real API reads. AI and email smoke tests need working adapters and controlled
recipients. Inbox receipt must be checked independently of provider acceptance.
