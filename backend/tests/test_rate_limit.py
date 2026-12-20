from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app import auth
from app.main import app
from app import main
from app.rate_limit import SlidingWindow
from test_auth import signed


def test_window_expiry_capacity_and_identity_isolation():
    now = [0]
    limit = SlidingWindow(limit=2, seconds=10, capacity=2, clock=lambda:now[0])
    limit.check("a")
    limit.check("a")
    with pytest.raises(HTTPException) as error:
        limit.check("a")
    assert error.value.headers["Retry-After"] == "10"
    limit.check("b")
    with pytest.raises(HTTPException):
        limit.check("c")
    now[0] = 10
    limit.check("a")
    limit.check("c")


def test_concurrent_requests_obey_limit():
    limiter = SlidingWindow(limit=5)
    def request(_):
        try:
            limiter.check("user")
            return True
        except HTTPException:
            return False
    with ThreadPoolExecutor(max_workers=12) as pool:
        assert sum(pool.map(request,range(50))) == 5


def test_verified_identity_limit_and_http_envelope(signed,monkeypatch):
    monkeypatch.setattr(auth, "user_requests", SlidingWindow(limit=1))
    def unavailable_database():
        raise HTTPException(503)
    monkeypatch.setitem(app.dependency_overrides, auth.connection, unavailable_database)
    user = uuid4()
    credentials = signed(user)
    with TestClient(app) as client:
        # Missing membership/database access may fail, but authentication consumes the quota.
        client.get("/me", headers=credentials)
        response = client.get("/me", headers={**credentials,"Origin":"http://localhost:5174"})
    assert response.status_code == 429
    assert response.json()["error"]["code"] == "RATE_LIMITED"
    assert int(response.headers["Retry-After"]) > 0
    assert response.headers["access-control-allow-origin"] == "http://localhost:5174"


def test_ip_limit_cors_and_health_exemption(monkeypatch):
    monkeypatch.setattr(main, "ip_requests", SlidingWindow(limit=2))
    with TestClient(app) as client:
        for _ in range(2):
            assert client.get("/openapi.json").status_code == 200
        response = client.get("/openapi.json", headers={"Origin":"http://localhost:5174"})
        assert response.status_code == 429
        assert response.headers["Retry-After"]
        assert response.headers["access-control-allow-origin"] == "http://localhost:5174"
        assert client.get("/health").status_code == 200
