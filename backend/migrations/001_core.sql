CREATE SCHEMA paytwin;
SET LOCAL search_path = paytwin, pg_catalog;
CREATE ROLE paytwin_app NOLOGIN NOBYPASSRLS;
CREATE TABLE organizations (
 id uuid PRIMARY KEY, name text NOT NULL, organization_type text NOT NULL CHECK(organization_type IN ('EXPORTER','BUYER')), demo boolean NOT NULL DEFAULT false
);
CREATE TABLE memberships (
 user_id uuid PRIMARY KEY REFERENCES auth.users(id), organization_id uuid NOT NULL REFERENCES organizations,
 representative boolean NOT NULL DEFAULT true, active boolean NOT NULL DEFAULT true, UNIQUE(user_id,organization_id)
);
CREATE TABLE relationships (
 id uuid PRIMARY KEY, exporter_org_id uuid NOT NULL REFERENCES organizations, buyer_org_id uuid NOT NULL REFERENCES organizations,
 agreed_version_id uuid NOT NULL, pending_change_id uuid, review_hold boolean NOT NULL DEFAULT false,
 hold_reason text, hold_started_at timestamptz, agreement_epoch bigint NOT NULL DEFAULT 1 CHECK(agreement_epoch>0),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0), CHECK(exporter_org_id<>buyer_org_id),
 CHECK(review_hold = (hold_reason IS NOT NULL AND hold_started_at IS NOT NULL))
);
CREATE TABLE instruction_versions (
 id uuid PRIMARY KEY, relationship_id uuid NOT NULL REFERENCES relationships, version_no integer NOT NULL CHECK(version_no>0),
 canonical_details jsonb NOT NULL CHECK(jsonb_typeof(canonical_details)='object'),
 fingerprint text NOT NULL CHECK(fingerprint ~ '^[0-9a-f]{64}$'), created_by uuid NOT NULL REFERENCES memberships,
 created_at timestamptz NOT NULL DEFAULT now(), UNIQUE(relationship_id,version_no), UNIQUE(relationship_id,id), UNIQUE(relationship_id,id,fingerprint)
);
ALTER TABLE relationships ADD FOREIGN KEY(id,agreed_version_id) REFERENCES instruction_versions(relationship_id,id) DEFERRABLE INITIALLY DEFERRED;
CREATE TABLE extraction_runs (
 id uuid PRIMARY KEY, relationship_id uuid NOT NULL REFERENCES relationships, created_by uuid NOT NULL REFERENCES memberships,
 raw_email text NOT NULL, structured_extraction jsonb, evidence_spans jsonb, corrected_fields jsonb, provider text, model text,
 prompt_version text, status text NOT NULL, created_at timestamptz NOT NULL DEFAULT now(), UNIQUE(relationship_id,id)
);
CREATE TABLE change_requests (
 id uuid PRIMARY KEY, relationship_id uuid NOT NULL REFERENCES relationships, source text NOT NULL, created_by uuid NOT NULL REFERENCES memberships,
 proposed_version_id uuid NOT NULL UNIQUE, base_version_id uuid NOT NULL, extraction_run_id uuid,
 status text NOT NULL CHECK(status IN ('AWAITING_EXPORTER_AUTHORIZATION','AWAITING_BUYER_ACCEPTANCE','AGREED','DENIED','REJECTED','EXPIRED','CANCELLED')),
 expires_at timestamptz NOT NULL, revision bigint NOT NULL DEFAULT 1 CHECK(revision>0), UNIQUE(relationship_id,id),
 CHECK(base_version_id<>proposed_version_id),
 FOREIGN KEY(relationship_id,base_version_id) REFERENCES instruction_versions(relationship_id,id),
 FOREIGN KEY(relationship_id,proposed_version_id) REFERENCES instruction_versions(relationship_id,id),
 FOREIGN KEY(relationship_id,extraction_run_id) REFERENCES extraction_runs(relationship_id,id)
);
CREATE UNIQUE INDEX one_open_change ON change_requests(relationship_id) WHERE status IN ('AWAITING_EXPORTER_AUTHORIZATION','AWAITING_BUYER_ACCEPTANCE');
ALTER TABLE relationships ADD FOREIGN KEY(id,pending_change_id) REFERENCES change_requests(relationship_id,id) DEFERRABLE INITIALLY DEFERRED;
CREATE TABLE decisions (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), relationship_id uuid NOT NULL, request_id uuid, instruction_version_id uuid NOT NULL,
 fingerprint text NOT NULL, actor_id uuid NOT NULL, organization_id uuid NOT NULL, decision text NOT NULL,
 agreement_epoch bigint NOT NULL CHECK(agreement_epoch>0), resolution_kind text NOT NULL CHECK(resolution_kind IN ('REQUEST','KEEP_CURRENT')),
 created_at timestamptz NOT NULL DEFAULT now(), CHECK((resolution_kind='REQUEST')=(request_id IS NOT NULL)),
 FOREIGN KEY(actor_id,organization_id) REFERENCES memberships(user_id,organization_id),
 FOREIGN KEY(relationship_id,request_id) REFERENCES change_requests(relationship_id,id),
 FOREIGN KEY(relationship_id,instruction_version_id,fingerprint) REFERENCES instruction_versions(relationship_id,id,fingerprint),
 UNIQUE(request_id,organization_id)
);
CREATE UNIQUE INDEX recovery_once ON decisions(relationship_id,organization_id,resolution_kind,agreement_epoch,instruction_version_id) WHERE request_id IS NULL;
CREATE TABLE transactions (
 id uuid PRIMARY KEY, relationship_id uuid NOT NULL REFERENCES relationships, invoice_ref text NOT NULL,
 amount numeric(17,2) NOT NULL CHECK(amount>0 AND amount<>'NaN'::numeric), currency text NOT NULL CHECK(currency ~ '^[A-Z]{3}$'),
 instruction_version_id uuid NOT NULL, revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),
 payment_state text NOT NULL CHECK(payment_state IN ('UNPAID','INITIATED','PAID_REPORTED')),
 FOREIGN KEY(relationship_id,instruction_version_id) REFERENCES instruction_versions(relationship_id,id), UNIQUE(relationship_id,id)
);
CREATE TABLE attestations (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), relationship_id uuid NOT NULL, transaction_id uuid NOT NULL,
 transaction_revision bigint NOT NULL CHECK(transaction_revision>0), instruction_version_id uuid NOT NULL, instruction_fingerprint text NOT NULL,
 agreement_epoch bigint NOT NULL CHECK(agreement_epoch>0), actor_id uuid NOT NULL, organization_id uuid NOT NULL, created_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(relationship_id,transaction_id) REFERENCES transactions(relationship_id,id),
 FOREIGN KEY(relationship_id,instruction_version_id,instruction_fingerprint) REFERENCES instruction_versions(relationship_id,id,fingerprint),
 FOREIGN KEY(actor_id,organization_id) REFERENCES memberships(user_id,organization_id),
 UNIQUE(transaction_id,transaction_revision,agreement_epoch,organization_id)
);
CREATE TABLE audit_events (
 event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(), relationship_id uuid NOT NULL REFERENCES relationships,
 actor_id uuid, organization_id uuid, action text NOT NULL, entity_ref uuid NOT NULL, details_ref uuid,
 created_at timestamptz NOT NULL DEFAULT now(), FOREIGN KEY(actor_id,organization_id) REFERENCES memberships(user_id,organization_id) MATCH FULL
);
CREATE TABLE notifications (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), recipient_user_id uuid NOT NULL REFERENCES memberships, event_id uuid NOT NULL REFERENCES audit_events,
 type text NOT NULL, entity_ref uuid NOT NULL, read_at timestamptz, created_at timestamptz NOT NULL DEFAULT now(), UNIQUE(event_id,recipient_user_id)
);
CREATE TABLE notification_outbox (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), event_id uuid NOT NULL REFERENCES audit_events, recipient uuid NOT NULL REFERENCES memberships,
 template text NOT NULL, attempts integer NOT NULL DEFAULT 0 CHECK(attempts>=0), next_attempt_at timestamptz NOT NULL DEFAULT now(),
 delivery_status text NOT NULL DEFAULT 'queued' CHECK(delivery_status IN ('queued','provider_accepted','failed')), provider_ref text, UNIQUE(event_id,recipient,template)
);
CREATE TABLE idempotency_records (
 actor_id uuid NOT NULL REFERENCES memberships, method text NOT NULL, path text NOT NULL, key text NOT NULL,
 request_hash text NOT NULL, stored_result jsonb, created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(actor_id,method,path,key)
);
REVOKE ALL ON SCHEMA paytwin FROM PUBLIC, anon, authenticated;
REVOKE ALL ON ALL TABLES IN SCHEMA paytwin FROM PUBLIC, anon, authenticated;
GRANT USAGE ON SCHEMA paytwin TO paytwin_app;
GRANT SELECT ON ALL TABLES IN SCHEMA paytwin TO paytwin_app;
GRANT INSERT ON instruction_versions, decisions, attestations, audit_events, notifications, notification_outbox, extraction_runs, transactions, change_requests, idempotency_records TO paytwin_app;
GRANT UPDATE ON relationships, transactions, notification_outbox TO paytwin_app;
GRANT UPDATE(status,revision) ON change_requests TO paytwin_app;
GRANT UPDATE(read_at) ON notifications TO paytwin_app;
GRANT UPDATE(stored_result) ON idempotency_records TO paytwin_app;
GRANT UPDATE(corrected_fields) ON extraction_runs TO paytwin_app;
DO $$
DECLARE t record;
BEGIN
 FOR t IN SELECT tablename FROM pg_tables WHERE schemaname='paytwin' LOOP
  EXECUTE format('ALTER TABLE paytwin.%I ENABLE ROW LEVEL SECURITY', t.tablename);
  EXECUTE format('CREATE POLICY backend_only ON paytwin.%I TO paytwin_app USING (true) WITH CHECK (true)', t.tablename);
 END LOOP;
END $$;
