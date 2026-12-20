"""Each test owns an independent limiter window, as it owns its database rollback."""
import pytest
from app import auth, main
from app.rate_limit import SlidingWindow


@pytest.fixture(autouse=True)
def independent_rate_windows(monkeypatch):
    monkeypatch.setattr(auth, "user_requests", SlidingWindow())
    monkeypatch.setattr(main, "ip_requests", SlidingWindow(limit=600))
