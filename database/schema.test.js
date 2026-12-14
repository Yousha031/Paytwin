import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';

const schemaUrl = new URL('./001_initial_schema.sql', import.meta.url);
const seedUrl = new URL('./002_seed_demo.sql', import.meta.url);

test('schema enforces version and approval invariants', async () => {
  const schema = await readFile(schemaUrl, 'utf8');

  assert.match(schema, /one_active_version_per_instruction/);
  assert.match(schema, /approver_id\s+IS NULL OR approver_id <> requester_id/);
  assert.match(schema, /status IN \('proposed', 'active', 'superseded', 'rejected'\)/);
});

test('seed contains all demo roles and clearly fictional payment data', async () => {
  const seed = await readFile(seedUrl, 'utf8');

  for (const role of ['requester', 'approver', 'buyer']) {
    assert.match(seed, new RegExp(`'${role}'`));
  }

  assert.match(seed, /PAY-001/);
  assert.match(seed, /Fictional account ending 4821/);
  assert.match(seed, /sampleData.*true/);
});
