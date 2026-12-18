# Contract 1.1.0 semantics

## Registry additions

M03 implements GET /relationships/{id}/versions, GET /relationships/{id}/versions/{version_id},
GET /relationships/{id}/instruction-diff?before_version_id=...&after_version_id=...,
and POST /relationships/{id}/instruction-preview. All require an active representative
in a participating organization. Missing or unrelated resources return 404.

Version pages order by descending version_no. The opaque cursor is the last version
UUID, checked against this relationship. Account/IBAN/routing values are masked in
version summaries. Use version detail for a full review panel. Existing Relationship
responses still contain the full agreed version per the original contract. Frontend
overview displays should mask those details as well.

Preview accepts expected_relationship_revision, base_version_id and reviewed_fields.
It computes values without persisting a version or changing any business state.
No Idempotency-Key is required for this computation. Incomplete forms return 200 with
missing_fields, complete=false, and null canonical_details/fingerprint. Invalid field
formats return 422 with safe field_errors. A stale base or revision returns 409.
Diffs include all normalized material changes, in canonical field order. Schema version
is fixed at 1. Optional fields may be null. Never treat an incomplete preview as a
submittable proposal. M05 must compute the fingerprint again under its write transaction.

Reviewed display strings are preserved separately from canonical values. PostgreSQL
blocks all UPDATE/DELETE of instruction snapshots. Initial existing rows backfill
reviewed_details from their stored canonical values. Version creation is an internal
transaction helper for M05. No public create/edit version endpoint is exposed in M03.
The helper leaves the agreed pointer and epoch unchanged.

CURRENT_AGREED comes from the relationship pointer. PREVIOUSLY_AGREED requires a prior
acceptance decision. Other snapshots are PROPOSED. History returns authorization and
agreement events independently from immutable payloads. The initial V1 events come
from the seed audit. The revoked=false field reflects the deferred revocation lifecycle,
which is outside the current prototype scope.

This is the initial proposed freeze for Person 2. No teammate acknowledgement or
contract commit is claimed. Business APIs are design-only until their modules ship.
All timestamps are UTC. All IDs are UUIDs. Fixtures are alternative snapshots with
a frozen clock of 2026-12-17T06:00:00Z, not production data or an executable seed.
Single reads return the object directly. Lists return items/next_cursor; notifications
also return unread_count. Cursors are opaque, tenant-bound, ordered by created_at/id.
Relationship pages use ascending relationship UUIDs and validate cursor ownership.
Invalid cursors return 422. Limit defaults to 25 and is at most 100.

## Identity and permissions

Supabase handles email/password sign-in; no custom API login, signup, MFA or password
storage. FastAPI must verify signature, issuer, audience and expiry and resolve active
membership from the database. Client organization IDs and allowed_actions grant no
authority. Nonparticipating tenants receive 404 for resources; a participant with the
wrong role receives 403. /health and /ready are public; every business path requires
Bearer authentication. /openapi.json is public design documentation.

Both participants may read their relationship, changes, transactions and audit; both
may submit a proposal and create/edit an UNPAID transaction. Exporter alone may
authorize/deny. Buyer alone may accept/reject. Only the submitting organization may
cancel an unexpired request before authorization. Authorized cancellation is blocked:
use rejection/expiry followed by two-party recovery. Notification read marking is
recipient-only and monotonic. Extraction runs are accessible only to their creator
within the participating organization; submission checks ownership and provenance.

## State transitions and locking

Creation always enters AWAITING_EXPORTER_AUTHORIZATION, including Exporter proposals;
the Exporter then explicitly authorizes the immutable submitted details. Buyer report
alone creates no hold. Authorize enters AWAITING_BUYER_ACCEPTANCE and starts a new
hold epoch exactly once per newly authorized proposal, including during an existing
hold. Deny enters DENIED without clearing any prior hold. Buyer acceptance enters
AGREED, changes the agreed pointer and clears that proposal's hold. Buyer rejection
enters REJECTED and retains the hold. Deadline checks precede all decisions. Expiry
after authorization retains hold; before authorization leaves any existing hold intact.

One open request per relationship. Terminal transitions atomically clear pending_change.
Every mutation increments the affected request/transaction revision and relationship
revision where relationship state changes. Authorization, acceptance, expiry, cancellation
and recovery serialize under the relationship lock. Always lock relationship first,
then request, then transactions ordered by UUID, then idempotency/decision records.
Transaction creation/edit/rebind/attest/payment reporting also lock the relationship
before the transaction, so agreement changes cannot race validation.

Keep-current requires a hold, no open pending change, and an unrevoked current version.
Each party confirms exact version/fingerprint/epoch. The first confirmation increments
relationship revision; the second party must reload and submit the fresh revision.
The second valid decision clears hold atomically. A newly authorized proposal increases
epoch and invalidates incomplete recovery decisions. Concurrent recovery/new proposal
must serialize; an open proposal blocks recovery completion. Recovery never restores
old transaction attestations. Store all old decisions and attestations as history.

## Transactions and payment reports

Create defaults to UNPAID/revision 1 and the current agreed version; reject creation
during hold. PATCH uses a complete replacement of invoice_ref/amount/currency, requires
UNPAID and a matching revision, and invalidates attestations by incrementing revision.
Rebind is explicit, UNPAID-only, targets the current agreed version with no hold, and
increments transaction revision. Attest requires UNPAID, no hold, matching version,
fingerprint, epoch and revisions. One effective attestation per organization and binding.
Amounts must be positive decimal strings with at most two decimals in this prototype;
no zero/negative values, exponents or floats. Currency must match the instruction.

Only Buyer reports UNPAID -> INITIATED, after atomic validation finds both current
attestations. Only Buyer reports INITIATED -> PAID_REPORTED; this records a historical
claim even if a later hold exists, with a reconciliation audit warning. No reverse or
direct UNPAID -> PAID_REPORTED transition. Payment reports never claim settlement.
Reporting changes payment_state without changing the invoice revision; it increments
audit state under lock. INITIATED/PAID_REPORTED cannot edit/rebind/attest. Confirmation
status for these records is REVALIDATION_REQUIRED with PAYMENT_ALREADY_INITIATED or
PAYMENT_REPORTED, preserving historical attestations; UI must prioritize payment_state.

Validation precedence: initiated/reported -> REVALIDATION_REQUIRED; relationship hold
-> REVIEW_HOLD; stale version/epoch or old attestations -> REVALIDATION_REQUIRED;
no attestations -> DRAFT; one current organization -> AWAITING_CONFIRMATIONS;
both current organizations -> BOTH_PARTIES_CONFIRMED. Validation is always fresh.

## Idempotency and failure semantics

Every mutation requires Idempotency-Key (1-128 characters). Scope is authenticated
actor + method + canonical path + key. Hash the validated canonical request. Reserve
the key atomically with the business transaction. Concurrent duplicates wait for the
first transaction; identical retries return its exact status/body before rechecking
stale revision. Reuse with different payload returns 409 IDEMPOTENCY_CONFLICT.
Rollback removes the reservation, allowing retry. Retain successful records throughout
the demo (at least seven days); do not expire them during a staging session.
An idempotent replay still requires a valid session and current tenant access.

Business state, audit event, in-app notifications and outbox writes commit together.
GET evaluates expiry as effective state and suppresses expired allowed_actions; the
worker/next command persists expiration once with the same atomic event writes.
429/503 responses include Retry-After when retry is safe. Never retry decisions with
a new key automatically. 401 returns to login; approvals require fresh review afterward.

## Canonical details and evidence

Details schema includes null optional fields and schema_version. Require nonblank
beneficiary/bank/country/currency and at least account_number or iban; optional values
must be null rather than empty. Trim outer whitespace; uppercase country/currency;
IBAN/SWIFT uppercase with ASCII spaces removed. Preserve account/routing punctuation
and leading zeros. Do not silently perform country-specific validation beyond this
contract. Preserve original reviewed display strings separately.

Fingerprint is SHA-256 of UTF-8 JSON of normalized Details, keys sorted lexicographically,
no insignificant whitespace, Unicode unescaped and all null fields included. No float
values. Evidence offsets are zero-based Unicode code points with exclusive end, against
unaltered email text; verify quote == input[start:end]. Fixture source texts are in
fixtures/extraction-inputs.json. Human corrections are stored separately from extraction.
20,000 code points maximum email input. The model has no tools or mutation authority.

## Notifications and frontend handoff

Email links use configured WORKSPACE_ORIGIN only; registered recipients only; never
include bank details or approval tokens. queued/provider_accepted/failed are distinct.
Actual inbox receipt needs external evidence. Poll in-app every 3-5 seconds only while
visible; use focus refetch and bounded backoff. Fixtures are development-only and must
be visibly marked. Release requires live Auth/API persistence and mock mode disabled.
