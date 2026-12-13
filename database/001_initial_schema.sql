BEGIN;

CREATE TABLE organizations (
  id uuid PRIMARY KEY,
  name text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE users (
  id uuid PRIMARY KEY,
  organization_id uuid NOT NULL REFERENCES organizations(id),
  display_name text NOT NULL,
  role text NOT NULL CHECK (role IN ('requester', 'approver', 'buyer')),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE payment_instructions (
  id uuid PRIMARY KEY,
  organization_id uuid NOT NULL REFERENCES organizations(id),
  reference text NOT NULL,
  active_version_id uuid,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (organization_id, reference)
);

CREATE TABLE instruction_versions (
  id uuid PRIMARY KEY,
  instruction_id uuid NOT NULL REFERENCES payment_instructions(id),
  version_number integer NOT NULL CHECK (version_number > 0),
  beneficiary text NOT NULL,
  bank_label text NOT NULL,
  branch_label text NOT NULL,
  masked_account text NOT NULL,
  swift_bic text NOT NULL,
  currency char(3) NOT NULL,
  status text NOT NULL CHECK (status IN ('proposed', 'active', 'superseded', 'rejected')),
  created_by uuid NOT NULL REFERENCES users(id),
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (instruction_id, version_number)
);

ALTER TABLE payment_instructions
  ADD CONSTRAINT payment_instructions_active_version_fk
  FOREIGN KEY (active_version_id) REFERENCES instruction_versions(id);

CREATE UNIQUE INDEX one_active_version_per_instruction
  ON instruction_versions (instruction_id)
  WHERE status = 'active';

CREATE TABLE change_decisions (
  id uuid PRIMARY KEY,
  version_id uuid NOT NULL UNIQUE REFERENCES instruction_versions(id),
  requester_id uuid NOT NULL REFERENCES users(id),
  approver_id uuid REFERENCES users(id),
  decision text NOT NULL DEFAULT 'pending'
    CHECK (decision IN ('pending', 'approved', 'rejected')),
  decided_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (approver_id IS NULL OR approver_id <> requester_id)
);

CREATE TABLE audit_events (
  id uuid PRIMARY KEY,
  organization_id uuid NOT NULL REFERENCES organizations(id),
  actor_id uuid REFERENCES users(id),
  action text NOT NULL,
  entity_type text NOT NULL,
  entity_id uuid NOT NULL,
  metadata jsonb NOT NULL DEFAULT '{}'::jsonb,
  occurred_at timestamptz NOT NULL DEFAULT now()
);

COMMIT;
