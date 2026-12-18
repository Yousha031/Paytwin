import os
import time
from types import SimpleNamespace
from uuid import uuid4

import jwt
import psycopg
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from app import auth
from app.main import app
from database import demo_id


@pytest.fixture
def signed(monkeypatch):
    private = ec.generate_private_key(ec.SECP256R1())
    monkeypatch.setattr(auth.settings,"supabase_url","https://example.invalid")
    monkeypatch.setattr(auth,"keys",lambda: SimpleNamespace(
        get_signing_key=lambda kid: SimpleNamespace(key=private.public_key())))

    def headers(user, signing=private, **changes):
        claims = dict(sub=str(user),iat=int(time.time()),exp=int(time.time())+300,
                      iss=auth.issuer(),aud="authenticated",role="authenticated")
        claims.update(changes)
        token = jwt.encode(claims,signing,algorithm="ES256",headers={"kid":"demo"})
        return {"Authorization":"Bearer "+token}
    return headers


def test_invalid_sessions(signed):
    user = uuid4()
    with TestClient(app) as client:
        invalid = [signed(user,**change) for change in [
            {"exp":1},{"iss":"https://wrong.invalid"},{"aud":"other"},
            {"role":"service_role"},{"is_anonymous":True},{"sub":"bad"}]]
        invalid += [signed(user,ec.generate_private_key(ec.SECP256R1())),{},{"Authorization":"Bearer broken"}]
        for headers in invalid:
            response = client.get("/me",headers=headers)
            assert response.status_code == 401
            assert response.json()["error"]["code"] == "UNAUTHENTICATED"


@pytest.mark.skipif(not os.getenv("PAYTWIN_AUTH_TEST_PORT"),reason="requires local M01 demo seed")
def test_isolation(signed):
    # The test-only endpoint exercises the guard without publishing a business command.
    probe = FastAPI()
    @probe.post("/exporter")
    def protected(actor=Depends(auth.require_role("EXPORTER"))):
        return actor

    with psycopg.connect(host="127.0.0.1",port=int(os.environ["PAYTWIN_AUTH_TEST_PORT"]),
                         dbname="postgres",user="postgres",row_factory=dict_row) as db:
        with db.transaction(force_rollback=True):
            db.execute("SET LOCAL search_path=paytwin,pg_catalog")
            users = {r["organization_type"]:r["user_id"] for r in db.execute(
                "SELECT organization_type,user_id FROM memberships JOIN organizations ON organizations.id=organization_id")}
            third, org = uuid4(), uuid4()
            db.execute("INSERT INTO auth.users(id,email) VALUES (%s,'third@example.invalid')",(third,))
            db.execute("INSERT INTO organizations VALUES (%s,'third','BUYER',true)",(org,))
            db.execute("INSERT INTO memberships(user_id,organization_id) VALUES (%s,%s)",(third,org))
            db.execute("SET LOCAL ROLE paytwin_app")
            app.dependency_overrides[auth.connection] = lambda: db
            probe.dependency_overrides[auth.connection] = lambda: db
            try:
                with TestClient(app) as client, TestClient(probe) as guard:
                    path = "/relationships/"+str(demo_id(1))
                    for role,user in users.items():
                        h = signed(user,organization_type="EXPORTER")
                        assert client.get("/me",headers=h).json()["organization_type"] == role
                        assert client.get(path,headers=h).status_code == 200
                        assert guard.post("/exporter",headers=h).status_code == (200 if role=="EXPORTER" else 403)
                    assert client.get(path,headers=signed(third)).status_code == 404
                    assert client.get("/relationships",headers=signed(third)).json()["items"] == []
                    assert client.get("/relationships?cursor="+str(demo_id(1)),headers=signed(third)).status_code == 422
                    db.execute("RESET ROLE")
                    db.execute("UPDATE memberships SET active=false WHERE user_id=%s",(third,))
                    db.execute("SET LOCAL ROLE paytwin_app")
                    assert client.get("/me",headers=signed(third)).status_code == 403
            finally:
                app.dependency_overrides.pop(auth.connection)
