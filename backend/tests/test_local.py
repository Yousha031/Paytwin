import pytest

from local import frontend_env, public_process_env


def test_only_public_keys_in_frontend(monkeypatch):
    for name in ("APP_DATABASE_URL", "SUPABASE_SERVICE_ROLE_KEY", "AI_API_KEY",
                 "BREVO_API_KEY", "VITE_DATABASE_URL", "DATABASE_URL"):
        monkeypatch.setenv(name, "private")
        assert name not in public_process_env()
    for bad in ("sb_secret_example", "service-role", ""):
        with pytest.raises(SystemExit):
            frontend_env("https://sample.supabase.co", bad, 8000)
    cfg=frontend_env("https://sample.supabase.co","sb_publishable_example",8000)
    assert cfg["VITE_API_BASE_URL"]=="http://127.0.0.1:8000"
    assert cfg["VITE_API_MODE"]=="live"


def test_local_auth_only_on_review_port():
    with pytest.raises(SystemExit):
        frontend_env("http://127.0.0.1:8017","local-review-only",8000)
    with pytest.raises(SystemExit):
        frontend_env("https://sample.supabase.co.evil.invalid","sb_publishable_x",8000)
    cfg=frontend_env("http://127.0.0.1:8017","local-review-only",8017)
    assert cfg["VITE_API_BASE_URL"]==cfg["VITE_SUPABASE_URL"]
