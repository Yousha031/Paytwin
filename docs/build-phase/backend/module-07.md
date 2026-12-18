# M07 notifications

Business commands commit the audit event, notification and queued mail together.
The API keeps serving notifications during Brevo outages. Recipient addresses come
from confirmed Supabase Auth accounts with active representative memberships.
Pasted email content and client-supplied addresses are never used for delivery.

## Worker

Apply database.py migrate using the migration owner. Run the worker separately
from FastAPI using the restricted APP_DATABASE_URL with a session pooler or direct
connection. Set EMAIL_PROVIDER=brevo, BREVO_API_KEY to a server-only API key with
Transactional email > All, EMAIL_FROM to a verified sender and WORKSPACE_ORIGIN
to the trusted frontend origin. Localhost links only work on the recipient's machine.
The worker sends HTTPS requests to Brevo and saves the returned messageId.

From the repository root, run the following only when ready to send queued mail.

```powershell
uv run --project backend --frozen python backend/mail_worker.py
```

Use --once for at most one due job. The worker uses SKIP LOCKED, a three-minute
lease and up to five send attempts. Retry delays are 30, 60, 120 and 240 seconds.
Missing or inactive recipients fail closed. The worker records a safe error class.
Brevo acceptance is distinct from actual inbox receipt. A crash after Brevo accepts
a message can produce a duplicate alert. Reprocessing never repeats a business action.
Email includes an event type, reference and portal link. Approval requires login.

## Person 2 handoff

GET /notifications returns the signed-in recipient's items, next_cursor and total
unread_count. Poll every 3â€“5 seconds while visible, back off on errors, pause in
hidden tabs and refresh on focus. Use PATCH /notifications/{id} with
{"read":"READ"} and Idempotency-Key. The first read timestamp is preserved.
Display queued, provider_accepted and failed separately. GET /changes/{id} includes
aggregate delivery counts. Never infer actual inbox receipt from a provider status.

## Verification

Local PostgreSQL tests exercise notification persistence during outages, bounded
retries, lease recovery, recipient isolation, read replay and safe message content.
Supabase migration 005 passed. Brevo delivery has not been verified. Live inbox receipt requires
confirmation from both recipients. No hosted worker or frontend integration was
started during backend implementation.
