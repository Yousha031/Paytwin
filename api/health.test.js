import assert from 'node:assert/strict';
import test from 'node:test';

import handler, { createHealthPayload } from './health.js';

test('createHealthPayload returns stable service metadata', () => {
  const now = new Date('2026-12-13T17:30:00.000Z');
  const payload = createHealthPayload(now, { NODE_ENV: 'test' });

  assert.equal(payload.ok, true);
  assert.equal(payload.service, 'paytwin-api');
  assert.equal(payload.version, '0.1.0');
  assert.equal(payload.environment, 'test');
  assert.equal(payload.dependencies.database, 'not_configured');
  assert.equal(payload.timestamp, now.toISOString());
});

test('health metadata reports database configuration without exposing its URL', () => {
  const databaseUrl = 'postgresql://demo:secret@example.invalid/paytwin';
  const payload = createHealthPayload(new Date(), { DATABASE_URL: databaseUrl });

  assert.equal(payload.dependencies.database, 'configured');
  assert.doesNotMatch(JSON.stringify(payload), /demo|secret|example\.invalid/);
});

test('health endpoint rejects non-GET requests', () => {
  const headers = new Map();
  let statusCode;
  let body;
  const response = {
    setHeader: (name, value) => headers.set(name, value),
    status: (value) => {
      statusCode = value;
      return response;
    },
    json: (value) => {
      body = value;
      return response;
    },
  };

  handler({ method: 'POST' }, response);

  assert.equal(statusCode, 405);
  assert.equal(headers.get('Allow'), 'GET');
  assert.equal(body.error, 'method_not_allowed');
});
