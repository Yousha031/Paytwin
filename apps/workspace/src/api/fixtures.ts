import {createApiClient} from './client'

const error = (code: string, message: string) => ({error: {code, message, field_errors: {}}})

// UI examples based on the plan. Person 1 owns the canonical response envelopes.
export const examples = {
  pending: [200, {status: 'AWAITING_EXPORTER_AUTHORIZATION'}],
  authorized: [200, {status: 'AWAITING_BUYER_ACCEPTANCE'}],
  agreed: [200, {status: 'AGREED'}],
  hold: [200, {review_hold: true}],
  expired: [200, {status: 'EXPIRED'}],
  denied: [200, {status: 'DENIED'}],
  stale: [200, {validation: {status: 'REVALIDATION_REQUIRED'}}],
  confirmed: [200, {validation: {status: 'BOTH_PARTIES_CONFIRMED'}}],
  extractionUnavailable: [503, error('EXTRACTION_UNAVAILABLE', 'Enter the details manually.')],
  mailQueued: [200, {notification_summary: {queued: 1, provider_accepted: 0, failed: 0}}],
  mailFailed: [200, {notification_summary: {queued: 0, provider_accepted: 0, failed: 1}}],
  unauthenticated: [401, error('SIGN_IN_REQUIRED', 'Please sign in again.')],
  forbidden: [403, error('FORBIDDEN', 'This account has no workspace access.')],
  conflict: [409, error('STALE_REVISION', 'Reload and review the latest version.')],
} as const

export async function readExample(name: keyof typeof examples) {
  if (!import.meta.env.DEV) throw new Error('Fixtures require the development server.')
  const request = createApiClient('https://fixtures.invalid', async () => 'fixture-only',
    async () => Response.json(examples[name][1], {status: examples[name][0]}))
  return request('/example', value => value)
}
