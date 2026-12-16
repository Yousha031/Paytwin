const SERVICE_NAME = 'paytwin-api';

export function createHealthPayload(now = new Date(), environment = process.env) {
  return {
    ok: true,
    service: SERVICE_NAME,
    version: '0.1.0',
    environment: environment.VERCEL_ENV || environment.NODE_ENV || 'development',
    dependencies: {
      database: environment.DATABASE_URL ? 'configured' : 'not_configured',
    },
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
