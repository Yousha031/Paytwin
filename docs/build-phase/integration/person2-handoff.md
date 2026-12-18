# Person 2 startup handoff

Base: a6be3e291b5b7fd40b31b0b676fd3d057c71ac4d. Person 1 preparation branch:
codex/person1-prerequisites. Changes are local and uncommitted; no remote publication
or teammate acknowledgement is assumed. Record the actual contract commit SHA before
parallel implementation begins.

Canonical inputs: contracts/v1/openapi.json, contracts/v1/semantics.md,
contracts/v1/fixtures/index.json and the indexed JSON snapshots. Regenerate with
python scripts/integration/build_contract.py; validate using backend/tests.
Person 2 consumes these read-only and generates its client inside apps/workspace.
Both parties must acknowledge semantics before treating this as the agreed freeze.

Person 2 owns apps/workspace setup, TypeScript/config/lockfile, development mocks,
hash routing, scoped styles, generated client, browser tests and library notices.
Do not modify the root app. No new frontend directory has been created by Person 1.

Backend local URL is http://localhost:8000; workspace origin is http://localhost:5174.
Only health/design-contract endpoints work in the bootstrap. /ready is 503, and
business endpoints are absent until the domain modules are implemented. Use the
fictional fixtures for independent development with a visible development-only marker.

Public Supabase URL/key and actual seed IDs are pending configuration/M01/M02.
Fixture UUIDs are stable examples, not evidence of provisioned Auth users or DB rows.
Public environment names are in deploy/.env.example. Secret fields in backend/.env
must never be copied to frontend code, fixtures or docs.

Important resolved design choices: no keep-current while a proposal is open;
pre-authorization cancellation by submitting organization only; Buyer-only forward
payment reports; consistent relationship-first locking; organization/epoch/version
bound recovery; no automatic approval replay after login.

Before integration Person 2 supplies its reviewed SHA, file list, dependency/license
manifest, screenshots, test commands and remaining gaps. Person 1 performs final
integration; shared staging migrations/resets remain Person 1-only.
