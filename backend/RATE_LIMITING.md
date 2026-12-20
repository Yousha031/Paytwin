# Prototype request limits

Verified identities have a 120-request sliding window per 60 seconds. Client IPs have a separate 600-request window, including failed authentication attempts. OPTIONS, health and readiness probes bypass the IP limit. Forwarded IP headers are ignored.

Rejected requests use the API error envelope with RATE_LIMITED, HTTP 429, Retry-After and no-store. Allowed browser origins receive CORS headers. In-memory counters use a lock and a bounded number of active keys. Capacity exhaustion rejects new keys rather than evicting active windows.

These limits cover one backend worker. They reset on restart. A deployment with multiple workers or replicas needs a shared limiter at the gateway or shared storage before relying on global quotas.

Run the complete backend suite with isolated disposable PostgreSQL clusters from the repository root.

```powershell
uv run --project backend --frozen backend/run_local_tests.py
```

The runner uses embedded PostgreSQL from scripts/integration and temporary random database passwords. It runs application integration tests on a seeded cluster and migration tests on a separate blank cluster. It does not use the shared application database.
