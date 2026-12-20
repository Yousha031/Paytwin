# Run PayTwin locally after pulling

Use Node.js 22.12+ with npm and uv. On Windows, installed tools must be on PATH.
Run commands from the repository root in PowerShell. First launch needs internet access
to install the locked Python and npm dependencies. Do not run a separate Vite server.
The launcher owns http://localhost:5174 and the local FastAPI process. Ctrl+C stops them.

## Get the integration branch

For the first checkout after the owner publishes this branch, use a clean working tree.

```powershell
git fetch origin
git switch --track origin/codex/local-integration
```

If the branch already exists locally, use `git switch codex/local-integration` and
`git pull --ff-only`. Pulling main alone will not include this work until it is merged.

## Connect two accounts by invitation

Each person opens http://localhost:5174/#/login in their own session, selects
**Sign up or manage invitations**, chooses Exporter or Buyer and registers only
their own email and password (at least 12 characters). For shared accounts,
confirm the email and return through **Already registered? Sign in**.

Either person enters the other person's email and selects **Create invitation**.
Share the code and inviter email privately. PayTwin does not email the code.
The recipient chooses **I have an invitation code**, enters the inviter email
and code, and selects **Accept invitation**. Both can now sign in normally.
Codes expire after 24 hours, and creating a replacement invalidates the old code.
The role is finalized when the invitation is accepted.

Review mode needs no email verification. Use fictional credentials only.
Shared registration is offered only by the local owner launcher with DATABASE_URL
and a previously seeded demo project. Supabase email verification is separate
from Brevo transaction notices. Without custom Supabase Auth SMTP, only project
team addresses can receive confirmation messages. Do not give the owner credentials
to teammates. They can sign in after the owner has linked the pair.

Each new pair gets separate companies, a V01 agreement and two sample invoices.
Each account can join one workspace. The original
demo reset and seed commands are intentionally restricted to single-pair databases.

## Option A — Test without keys

```powershell
uv run --project backend --frozen backend/local.py review
```

Open http://localhost:5174/#/login in two tabs. Use buyer@example.invalid in one
and exporter@example.invalid in the other. Both use the fictional password
`local-review`. Click **Open workspace**. **Explore frontend demo** opens the separate
in-memory simulation. The browser login session clears on refresh.

This starts an isolated PostgreSQL cluster, applies all migrations, seeds
both companies and starts the real FastAPI business routes on loopback port 8017.
The sign-in endpoint is a local test double. Both tabs share records until the
launcher exits. Groq, Supabase and email delivery are disabled. No hosted setup
or locally installed database is required. Native binaries are locked for Windows
x64, Linux x64/arm64 and macOS x64/arm64. Run as a regular user. Tested on Windows x64.

For an automatic check that exits after verification, add `--verify` to the review command.

## Option B — Use the shared Supabase project, Groq and Brevo

### Owner only, once for this project's existing migrated database

1. Confirm that the Supabase project is dedicated to this demo and you control
   both addresses or have the team's permission to create their demo accounts.
   Apply migrations through 006 with `uv run --project backend --frozen backend/database.py migrate` before using invitations or profiles. Do not run the unrelated root sample SQL.
2. In the owner's ignored `backend/.env`, verify DEMO_EXPORTER_EMAIL and
   DEMO_BUYER_EMAIL. Set APP_ENV=demo and DEMO_ENVIRONMENT=true temporarily.
   The owner needs DATABASE_URL and SUPABASE_SERVICE_ROLE_KEY for this step.
3. Run the following command. It creates missing confirmed accounts without a
   verification email, signs in both accounts, seeds the shared relationship and
   invoices, then verifies /me and relationship access. Enter separate passwords
   of at least 12 characters privately. For an existing account enter its current
   password. The command does not reset passwords. If interrupted, rerun with
   the same passwords. Save them in a password manager.

```powershell
uv run --project backend --frozen backend/demo_auth.py --create
```

4. Restore APP_ENV=development and DEMO_ENVIRONMENT=false. Never use the reset
   command on the shared database. Share demo credentials privately.

### Each developer running a local FastAPI server

If you have no backend configuration yet, copy the template once.

```powershell
if (!(Test-Path backend/.env)) { Copy-Item backend/.env.example backend/.env }
```

Keep defaults for ports and origins. Fill these entries in your own ignored backend/.env.

| Setting | What to use |
| --- | --- |
| SUPABASE_URL | Shared project HTTPS URL |
| SUPABASE_PUBLISHABLE_KEY | Public sb_publishable_ key from that project |
| APP_DATABASE_URL | Restricted Postgres runtime login with paytwin_app membership, session pooler port 5432 or direct TLS. Obtain privately from the owner. |
| AI_API_KEY | Groq API key for real extraction. Without it use manual review. |
| BREVO_API_KEY and EMAIL_FROM | Only on the mail worker machine. Use a transactional send key and a verified Brevo sender. |

The owner should use distinct restricted credentials per trusted developer when possible.
The runtime login grants direct business data access. Only give it to someone authorized
to operate the backend. Do not share the owner's whole .env, DATABASE_URL, admin key
or personal provider keys. Use a secret manager for private values. The launcher supplies
the public Vite settings automatically. No frontend .env is required.

Start each laptop with this command. The API listens on 127.0.0.1:8000. Expiry checks
run once per minute. The normal login uses the real demo email and password.

```powershell
uv run --project backend --frozen backend/local.py start
```

On the designated mail machine, run the following commands instead. The check uses
a fictional Groq prompt and a Brevo sandbox message. It checks the database and
Auth configuration and requires the seeded relationship. The second command sends
**real queued and future emails**. Review pending jobs before enabling it. Only
one developer needs to run the worker for the shared project. When it is off,
mail remains queued. A localhost link in an email opens the recipient's own computer.

```powershell
uv run --project backend --frozen backend/local.py check
uv run --project backend --frozen backend/local.py start --send-mail
```

Use fictional bank details only. Real extraction transmits pasted text to Groq.
A provider acceptance status cannot prove inbox delivery.

## My profile

Open My profile from the signed-in workspace. Email and role come from your session
and membership. Partners see the company name. Profile edits never change the
agreed beneficiary or payment details. Cancel pending codes during setup and
archive or restore accepted invitations in My profile. Review data expires when
the launcher stops.

## Walkthrough

1. Open http://localhost:5174/#/login, sign in and click Open workspace on both sides.
2. As buyer, change the bank name, preview and report it. As exporter, click Refresh
   and authorize. Refresh the buyer view and accept.
3. On Transactions, rebind the unpaid invoice, attest and refresh the other side to attest.
4. Inspect History, Inbox and Audit. Test rejection and confirm keeping the current
   version on both sides. Inbox polls automatically. Refresh other views for remote changes.

## Troubleshooting

- Stop other processes on ports 5174 and 8000 or 8017 before launch.
- If dependencies changed after pulling, run `npm ci --prefix apps/workspace`.
  For a damaged review binary install, run `npm ci --prefix scripts/integration --include=optional`.
- If startup reports missing demo records, the owner must finish the one-time setup.
  Never work around it with a service-role key on the frontend.
- Keep the local runner and test auth out of deployment. No hosting configuration is changed here.
