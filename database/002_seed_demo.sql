BEGIN;

-- Fictional identifiers and payment details for the PAYTWIN demonstration only.
INSERT INTO organizations (id, name)
VALUES ('10000000-0000-4000-8000-000000000001', 'Bengal Looms Export Ltd. - Sample');

INSERT INTO users (id, organization_id, display_name, role)
VALUES
  (
    '20000000-0000-4000-8000-000000000001',
    '10000000-0000-4000-8000-000000000001',
    'Rafi - Export operations',
    'requester'
  ),
  (
    '20000000-0000-4000-8000-000000000002',
    '10000000-0000-4000-8000-000000000001',
    'Nadia - Finance reviewer',
    'approver'
  ),
  (
    '20000000-0000-4000-8000-000000000003',
    '10000000-0000-4000-8000-000000000001',
    'Buyer demo user',
    'buyer'
  );

INSERT INTO payment_instructions (id, organization_id, reference)
VALUES (
  '30000000-0000-4000-8000-000000000001',
  '10000000-0000-4000-8000-000000000001',
  'PAY-001'
);

INSERT INTO instruction_versions (
  id,
  instruction_id,
  version_number,
  beneficiary,
  bank_label,
  branch_label,
  masked_account,
  swift_bic,
  currency,
  status,
  created_by
)
VALUES (
  '40000000-0000-4000-8000-000000000001',
  '30000000-0000-4000-8000-000000000001',
  1,
  'Bengal Looms Export Ltd. - Sample',
  'Demo Commercial Bank A',
  'Dhaka Corporate Branch',
  'Fictional account ending 4821',
  'DEMOBDD1',
  'USD',
  'active',
  '20000000-0000-4000-8000-000000000001'
);

UPDATE payment_instructions
SET active_version_id = '40000000-0000-4000-8000-000000000001'
WHERE id = '30000000-0000-4000-8000-000000000001';

INSERT INTO audit_events (
  id,
  organization_id,
  actor_id,
  action,
  entity_type,
  entity_id,
  metadata
)
VALUES (
  '50000000-0000-4000-8000-000000000001',
  '10000000-0000-4000-8000-000000000001',
  '20000000-0000-4000-8000-000000000001',
  'instruction.version.activated',
  'instruction_version',
  '40000000-0000-4000-8000-000000000001',
  '{"reference":"PAY-001","version":"V01","sampleData":true}'::jsonb
);

COMMIT;
