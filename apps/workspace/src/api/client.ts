export class ApiError extends Error {
  constructor(readonly status: number, readonly code: string, message: string,
    readonly fieldErrors: Record<string, unknown> = {}, readonly retryAfter: string | null = null) {
    super(message)
  }
}

type JSONDecoder<T> = (value: unknown) => T
type Transport = (request: Request) => Promise<Response>
type Command = { method: 'POST' | 'PATCH'; body: unknown; idempotencyKey: string }

function object(value: unknown): Record<string, unknown> {
  return value && typeof value === 'object' && !Array.isArray(value)
    ? value as Record<string, unknown> : {}
}

export function createApiClient(base: string, accessToken: () => Promise<string | null>,
  transport: Transport = request => fetch(request)) {
  const api = new URL(base)
  const local = ['localhost', '127.0.0.1'].includes(api.hostname)
  if ((api.protocol !== 'https:' && !(local && api.protocol === 'http:'))
      || api.username || api.password || api.search || api.hash) {
    throw new Error('Invalid workspace API URL')
  }

  return async function request<T>(path: string, decode: JSONDecoder<T>, command?: Command, signal?: AbortSignal) {
    const root = api.href.replace(/\/+$/, '')
    if (!path.startsWith('/') || path.startsWith('//') || path.includes('\\')) throw new Error('Invalid API path')
    const url = new URL(root + path)
    if (!url.href.startsWith(root + '/')) throw new Error('Invalid API path')
    const token = await accessToken()
    if (!token) throw new ApiError(401, 'SIGN_IN_REQUIRED', 'Please sign in again.')
    const headers = new Headers({ Accept: 'application/json', Authorization: 'Bearer ' + token })
    if (command) {
      if (!command.idempotencyKey.trim()) throw new Error('An idempotency key is required')
      headers.set('Content-Type', 'application/json')
      headers.set('Idempotency-Key', command.idempotencyKey)
    }
    const response = await transport(new Request(url, {
      method: command?.method ?? 'GET', headers, signal, redirect: 'error', cache: 'no-store',
      ...(command && { body: JSON.stringify(command.body) }),
    }))
    const payload: unknown = await response.json().catch(() => undefined)
    if (response.ok) return decode(payload)

    const envelope = object(payload)
    const error = object(envelope.error)
    const fields = object(error.field_errors)
    if (response.status === 422 && Array.isArray(envelope.detail)) {
      const validationFields = Object.create(null) as Record<string, unknown>
      for (const issue of envelope.detail) {
        const { loc, msg } = object(issue)
        if (Array.isArray(loc) && typeof msg === 'string') {
          validationFields[loc.filter((part, index) => index !== 0 || part !== 'body').join('.')] = msg
        }
      }
      throw new ApiError(422, 'VALIDATION_ERROR', 'Review the highlighted fields.', validationFields)
    }
    throw new ApiError(response.status,
      typeof error.code === 'string' ? error.code : 'HTTP_' + response.status,
      typeof error.message === 'string' ? error.message : 'The workspace request failed.',
      fields, response.headers.get('Retry-After'))
  }
}
