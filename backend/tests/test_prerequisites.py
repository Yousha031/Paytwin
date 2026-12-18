import hashlib
import json
from pathlib import Path

from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator, FormatChecker
from openapi_spec_validator import validate

from app.main import app

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ROOT / "contracts/v1"
spec = json.loads((CONTRACT / "openapi.json").read_text())


def test_openapi_and_all_indexed_fixtures():
    validate(spec)
    index = json.loads((CONTRACT / "fixtures/index.json").read_text())
    for item in index["fixtures"]:
        schema = {"$ref": f"#/components/schemas/{item['schema']}", "components": spec["components"]}
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(
            json.loads((CONTRACT / "fixtures" / item["file"]).read_text()))


def test_fingerprints_and_evidence():
    index = json.loads((CONTRACT / "fixtures/index.json").read_text())
    sources = json.loads((CONTRACT / "fixtures/extraction-inputs.json").read_text())
    def walk(value):
        if isinstance(value, dict):
            if "canonical_details" in value:
                if value["canonical_details"] is None:
                    assert value["fingerprint"] is None and value["complete"] is False
                else:
                    raw = json.dumps(value["canonical_details"], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
                    assert value["fingerprint"] == hashlib.sha256(raw).hexdigest()
            if value.get("id") in sources:
                for evidence in value["evidence"]:
                    assert sources[value["id"]][evidence["start"]:evidence["end"]] == evidence["quote"]
            for child in value.values(): walk(child)
        elif isinstance(value, list):
            for child in value: walk(child)
    for item in index["fixtures"]:
        walk(json.loads((CONTRACT / "fixtures" / item["file"]).read_text()))


def test_unconfigured_database_is_not_ready(monkeypatch):
    from app.auth import settings, SecretStr
    monkeypatch.setattr(settings, "app_database_url", SecretStr(""))
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        response = client.get("/ready")
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "DEPENDENCY_UNAVAILABLE"
        assert client.get("/openapi.json").json() == spec
        assert client.get("/relationships").status_code == 401


def test_only_configured_origin_can_preflight_mutations():
    with TestClient(app) as client:
        for origin, expected in [("http://localhost:5174", 200), ("https://untrusted.invalid", 400)]:
            response = client.options("/transactions", headers={"Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Authorization,Idempotency-Key,Content-Type"})
            assert response.status_code == expected
            if expected == 200: assert response.headers["access-control-allow-origin"] == origin
            else: assert "access-control-allow-origin" not in response.headers
