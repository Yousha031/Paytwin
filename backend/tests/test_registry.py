import json
import os
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from app import auth
from app.main import app
from app.instructions import CompleteDetails, fingerprint
from app.registry import create_snapshot
from database import demo_id
from test_auth import signed
from test_instructions import DETAILS
from test_prerequisites import spec
from jsonschema import Draft202012Validator, FormatChecker


def contract_check(schema_name, value):
    Draft202012Validator({"$ref":f"#/components/schemas/{schema_name}","components":spec["components"]},
                         format_checker=FormatChecker()).validate(value)


@pytest.fixture
def registry_db():
    port = os.getenv("PAYTWIN_AUTH_TEST_PORT")
    if not port:
        pytest.skip("requires isolated migrated/seeded PostgreSQL")
    with psycopg.connect(host="127.0.0.1",port=int(port),dbname="postgres",user="postgres",row_factory=dict_row) as db:
        with db.transaction(force_rollback=True):
            db.execute("SET LOCAL search_path=paytwin,pg_catalog")
            yield db


def test_immutable_versions_tenant_reads_and_previews(registry_db,signed):
    db = registry_db
    actor = db.execute("SELECT user_id FROM memberships WHERE organization_id=%s",(demo_id(4),)).fetchone()["user_id"]
    v1 = db.execute("SELECT * FROM instruction_versions WHERE id=%s",(demo_id(11),)).fetchone()
    raw = dict(DETAILS, bank_name=" Sample Bank B ",account_number="0000123457")
    db.execute("SET LOCAL ROLE paytwin_app")
    second = create_snapshot(db,demo_id(1),actor,CompleteDetails(**raw))
    assert second["version_no"] == 2
    assert second["reviewed_details"] == raw
    assert second["canonical_details"]["bank_name"] == "Sample Bank B"
    assert v1["canonical_details"] == DETAILS
    assert second["fingerprint"] != v1["fingerprint"]
    assert db.execute("SELECT agreed_version_id FROM relationships").fetchone()["agreed_version_id"] == v1["id"]
    for query in ("UPDATE instruction_versions SET version_no=99", "DELETE FROM instruction_versions"):
        with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
            db.execute(query)
    db.execute("RESET ROLE")
    for query in ("UPDATE instruction_versions SET canonical_details='{}'", "DELETE FROM instruction_versions"):
        with pytest.raises(psycopg.errors.ObjectNotInPrerequisiteState), db.transaction():
            db.execute(query)
    third, org = uuid4(), uuid4()
    db.execute("INSERT INTO auth.users(id,email) VALUES (%s,'third-registry@example.invalid')",(third,))
    db.execute("INSERT INTO organizations VALUES (%s,'third','BUYER',true)",(org,))
    db.execute("INSERT INTO memberships(user_id,organization_id) VALUES (%s,%s)",(third,org))
    db.execute("SET LOCAL ROLE paytwin_app")
    app.dependency_overrides[auth.connection] = lambda: db
    root = f"/relationships/{demo_id(1)}"
    body = {"expected_relationship_revision":1,"base_version_id":str(v1["id"]),"reviewed_fields":raw}
    try:
        with TestClient(app) as client:
            h = signed(actor)
            listing = client.get(root+"/versions?limit=1",headers=h)
            assert listing.status_code == 200
            first = listing.json()
            contract_check("VersionHistoryPage",first)
            assert first["items"][0]["id"] == str(second["id"])
            assert first["items"][0]["masked_details"]["account_number"] == "••••3457"
            assert "0000123457" not in listing.text
            older = client.get(root+"/versions?cursor="+first["next_cursor"],headers=h).json()
            assert older["items"][0]["id"] == str(v1["id"])
            assert older["next_cursor"] is None
            assert len(older["items"][0]["agreements"]) == 1
            detail = client.get(root+f"/versions/{second['id']}",headers=h).json()
            contract_check("VersionDetail",detail)
            assert detail["canonical_details"]["account_number"] == "0000123457"
            assert detail["reviewed_details"] == raw
            result = client.post(root+"/instruction-preview",headers=h,json=body)
            assert result.status_code == 200
            contract_check("InstructionPreview",result.json())
            assert result.json()["fingerprint"] == fingerprint(CompleteDetails(**raw))
            assert result.json()["changed_field_count"] == 2
            stored_diff = client.get(root+f"/instruction-diff?before_version_id={v1['id']}&after_version_id={second['id']}",headers=h)
            contract_check("InstructionDiff",stored_diff.json())
            assert stored_diff.json()["diff"] == result.json()["diff"]
            missing = client.post(root+"/instruction-preview",headers=h,json={**body,"reviewed_fields":{"bank_name":"Sample"}})
            assert missing.status_code == 200 and not missing.json()["complete"]
            stale = client.post(root+"/instruction-preview",headers=h,json={**body,"expected_relationship_revision":2})
            assert stale.status_code == 409 and stale.json()["error"]["code"] == "STALE_REVISION"
            invalid = client.post(root+"/instruction-preview",headers=h,json={**body,"reviewed_fields":{**raw,"account_number":12345}})
            assert invalid.status_code == 422
            assert "reviewed_fields.account_number" in invalid.json()["error"]["field_errors"]
            assert "12345" not in invalid.text
            for path in (root+"/versions",root+f"/versions/{second['id']}",root+f"/instruction-diff?before_version_id={v1['id']}&after_version_id={second['id']}"):
                assert client.get(path,headers=signed(third)).status_code == 404
                assert client.get(path).status_code == 401
            assert client.post(root+"/instruction-preview",headers=signed(third),json=body).status_code == 404
            assert client.get(root+f"/versions/{uuid4()}",headers=h).status_code == 404
            assert client.get(root+"/versions?cursor="+str(uuid4()),headers=h).status_code == 422
            assert db.execute("SELECT count(*) FROM instruction_versions").fetchone()["count"] == 2
    finally:
        app.dependency_overrides.pop(auth.connection)


def test_snapshot_rolls_back_with_its_command(registry_db):
    db = registry_db
    actor = db.execute("SELECT user_id FROM memberships LIMIT 1").fetchone()["user_id"]
    db.execute("SET LOCAL ROLE paytwin_app")
    with db.transaction(force_rollback=True):
        row = create_snapshot(db,demo_id(1),actor,CompleteDetails(**dict(DETAILS,account_number="0000123457")))
        assert row["version_no"] == 2
    assert db.execute("SELECT count(*) FROM instruction_versions").fetchone()["count"] == 1
