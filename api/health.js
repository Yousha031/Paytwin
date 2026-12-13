const SERVICE_NAME = 'paytwin-api';

export function createHealthPayload(now = new Date()) {
  return {
    ok: true,
    service: SERVICE_NAME,
    version: '0.1.0',
    environment: process.env.VERCEL_ENV || process.env.NODE_ENV || 'development',
    timestamp: now.toISOString(),
  };
}

export default function handler(request, response) {
  if (request.method !== 'GET') {
    response.setHeader('Allow', 'GET');
    return response.status(405).json({
      ok: false,
      error: 'method_not_allowed',
      message: 'Use GET for this endpoint.',
    });
  }

  response.setHeader('Cache-Control', 'no-store');
  return response.status(200).json(createHealthPayload());
}
