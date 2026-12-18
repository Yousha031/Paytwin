# Module 6 transactions

Use the authenticated API and contracts/v1/openapi.json version 1.4.0.
Supply Idempotency-Key on each POST and PATCH. Reuse the same key for retries
of the same intent. Replays return historical responses. Refetch after a conflict.

1. POST /transactions with relationship_id, expected_relationship_revision,
   instruction_version_id, invoice_ref, amount and currency. Use positive decimal
   strings with at most two fractional digits. Currency must match the agreement.
2. GET /relationships/{id}/transactions for UUID cursor pagination. Use GET
   /transactions/{id} for the full record. Mask bank identifiers in overview UI.
3. POST /transactions/{id}/attestations after explicit review. Each organization
   submits the transaction and relationship revisions, exact instruction ID and
   fingerprint, and expected agreement epoch. Use the TransactionCommand schema.
4. GET /transactions/{id}/validation for a fresh result. Check payment_state first.
   Two current organizations must confirm the same binding. Historical signatures
   remain visible after edits, changes of agreement and keep-current recovery.
5. PATCH /transactions/{id} with the current transaction revision and all invoice
   fields. Warn that edits invalidate confirmations. During a hold edits are blocked.
   A replacement agreement requires explicit POST /transactions/{id}/rebind with
   the new instruction and TransactionCommand preconditions. If currency changed,
   first review and edit the invoice currency and amount. Both parties must reconfirm.
6. Only Buyer reports INITIATED after valid dual confirmation, then PAID_REPORTED
   through POST /transactions/{id}/payment-state. These are manual historical claims.
   Never suggest paying again. Initiated records require reconciliation and paid
   records preserve history. Neither can be edited, rebound or attested.

Migration 004 derives a SHA-256 digest from the PostgreSQL JSON array of format
version, transaction ID, revision, invoice, fixed-scale amount, currency, version
ID, instruction fingerprint and epoch. Prior unverifiable history stays nullable
and cannot count. Reads and commands lock the relationship before the invoice.

Local PostgreSQL tests cover lifecycle, replay, stale revisions, both recovery
paths and historical records. Supabase has the migration and runtime permissions.
Hosted two-user verification awaits memberships. Email dispatch is outside M06.
