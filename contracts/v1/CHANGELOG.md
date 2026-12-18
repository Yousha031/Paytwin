# Contract changelog

## 1.5.0 — M07

GET /notifications and PATCH /notifications/{id} are available. Each notification
includes relationship_id and delivery_status. Health reports m07.

## 1.4.0 — M06

Transaction creation, listing, detail, edit, rebind, attestation, validation and
manual payment reports are implemented. Validation includes current relationship
and invoice revisions, agreed version ID, hold, epoch, payment state and history.
Attestations include version ID and transaction fingerprint. Added draft and
initiated examples. See docs/build-phase/backend/module-06.md.

## 1.3.0 — M05

Change commands and keep-current confirmations are available. Refresh relationship
revision after each command. Added recovery-required and recovered-v1 fixtures.
See docs/build-phase/backend/module-05.md for action rules and expiry behavior.

## 1.2.0 — M04

Added creator-only extraction detail and review routes. Creation accepts an optional
relationship_id and requires it when the actor has multiple relationships.
Responses include latency_ms and relationship_id. Health reports m04.
See docs/build-phase/backend/module-04.md for retry and manual review behavior.

## 1.1.0 — 2026-12-17

Add authenticated M03 version history, version details, stored-version diff, and
stateless draft-preview endpoints with five fixtures. History pages mask account,
IBAN and routing identifiers. Detail reads preserve full reviewed and canonical
values. Incomplete previews return missing fields with null canonical payload and
fingerprint. Raw form input accepts formatting that canonical normalization resolves.
The preview has no business side effects and needs no Idempotency-Key. M05 submissions
remain separate and must revalidate all details and revisions.
Health now reports phase m03. Person 2 acknowledgement remains pending.

## 1.0.0 — 2026-12-17

Initial concrete OpenAPI, typed fixtures and transition semantics for independent
frontend work. Defines cancellation, recovery/open-proposal exclusion, payment-report
commands, idempotency, consistent lock order, evidence offsets and canonical hashing.
Status: prepared locally; teammate acknowledgement and Git commit SHA pending.

Person 1 owns this directory. Person 2 generates its client in apps/workspace and
reports contract issues. Breaking changes require a version/changelog/fixture update
and explicit acknowledgement before both implementations adopt them.
