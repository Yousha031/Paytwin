# M05 change and recovery handoff

Use the authenticated API and contracts/v1/openapi.json version 1.3.0.
Each POST requires a distinct Idempotency-Key per intent. Reuse the same key and
payload on a network retry. After success or conflict, reload both the relationship
and change. A replay returns the original response, which may now be historical.

1. POST /relationships/{id}/changes with base_version_id, expected_relationship_revision,
   reviewed_fields and extraction_run_id. Use null for manual entry. A referenced
   extraction must be owned by the actor, reviewed, unused and match the same
   relationship and normalized fields. Only one proposal may be open.
2. GET /changes/{id} for the submitted version, diff, decisions and allowed_actions.
   POST /changes/{id}/authorize or /deny as Exporter. The submitter may /cancel
   before authorization. Each decision binds both revisions and the proposed ID and hash.
3. Authorization advances the epoch once and places the relationship on hold.
   Buyer /accept switches the agreed pointer and clears the hold. Buyer /reject
   retains the hold. No prior transaction attestations are rewritten.
4. When no request is open, both parties may POST /relationships/{id}/keep-current-confirmations
   for the same unrevoked version, hash and epoch. Reload the relationship revision
   after the first confirmation. The second clears the hold. A replacement
   authorization advances the epoch, invalidating earlier recovery decisions.

The prototype deadline is 24 hours from submission. GET /changes/{id} and workflow
commands enforce expiry. A relationship listing may still show a pending pointer
until expiry is processed. Run backend/expire_changes.py periodically for unattended
expiry, up to 100 requests per run. No hosted schedule has been installed.
An expired authorization leaves the hold intact. Business state, audit, notifications
and outbox records commit together. Actual email dispatch belongs to M07.

Migration 003 was applied to Supabase. The two-user workflow was exercised on
local PostgreSQL with synthetic sessions. The hosted project had no memberships
at verification time. Seeded live login and Person 2 browser checks remain pending.
