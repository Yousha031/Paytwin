# M03 instruction registry

Implemented on 17 December 2026. The existing root frontend and Person 2's workspace
remain outside these backend changes.

## Behavior

Reviewed input accepts nullable draft fields. A complete snapshot requires beneficiary,
bank name, two-letter country, three-letter currency, and an account number or IBAN.
SWIFT/BIC and IBAN receive format checks when provided. These checks establish syntax
only. They do not verify bank identity, account ownership, or IBAN issuance.

Canonical normalization trims outer whitespace, uppercases country and currency,
and uppercases/removes ASCII spaces from IBAN and SWIFT. Account numbers and routing
values preserve punctuation and zeros. Original reviewed strings are saved separately.
SHA-256 binds all canonical fields, explicit nulls, and schema_version=1 using UTF-8
JSON with sorted keys and no insignificant spaces. Material differences are returned
in a fixed field order. Formatting-only IBAN/SWIFT changes compare equal.

Migration 002 adds reviewed_details, backfills older snapshots from their canonical
values, and blocks UPDATE/DELETE of versions. The migration runner verifies checksums
and replays safely. The internal create_snapshot helper locks the relationship,
assigns the next version number and inserts the immutable payload within its caller's
transaction. It checks active membership and never changes the agreed pointer.
M05 will attach snapshots to immutable change requests and create workflow decisions.

## Frontend handoff

The canonical OpenAPI contract is now 1.1.0 with five new fixtures. All registry
endpoints require a Bearer session from an active participating representative.

| Endpoint | Purpose |
|---|---|
| GET /relationships/{id}/versions | Paginated history with masked identifiers |
| GET /relationships/{id}/versions/{version_id} | Full reviewed/canonical detail and decision timestamps |
| GET /relationships/{id}/instruction-diff | Compare before_version_id and after_version_id query parameters |
| POST /relationships/{id}/instruction-preview | Read-only form preview with a server-computed fingerprint |

Preview takes expected_relationship_revision, base_version_id and reviewed_fields.
Incomplete input yields missing_fields, complete=false and a null fingerprint. Invalid
formats return 422 with safe field_errors. Stale base/revision returns 409. Preview
does not persist versions and does not need Idempotency-Key. A later submission must
revalidate the fields under the M05 transaction.

History sorts newest version first. Use next_cursor to request the next page. Full
account/IBAN/routing values are available on detail reads. Existing relationship
responses still contain the full agreed-version object from contract 1.0.0, so frontend
overview components should mask those values when displaying general summaries.
Version status comes from the current agreed pointer and past acceptance decisions.
Initial V1 authorization/agreement timestamps use the seed's audit events.

## Verification

The full suite passes on two local PostgreSQL 19 clusters. The fresh cluster tests
migration replay, repeatable seed/reset and database permissions. The seeded cluster
tests the 001-to-002 upgrade, immutable snapshots, rollback, tenant isolation,
pagination, masked lists, full detail reads, preview errors, stored diffs and response
schemas. Normalization tests cover leading zeros, one-character changes, Unicode,
invalid field types and incomplete drafts.

Migration 002 is applied in Supabase. The secret key was verified with the Admin API
without printing it. Both configured demo Auth users and memberships are still absent,
so live two-user sign-in and authenticated hosted registry reads remain pending.
No Auth account was created or assigned a password during this module.
The existing Starlette/httpx test-client deprecation warning remains nonblocking.
M04 AI extraction and M05 approval endpoints have not started.
