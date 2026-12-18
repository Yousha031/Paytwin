from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from app import auth, changes
from app.main import app
from database import demo_id
from test_auth import signed
from test_registry import registry_db, contract_check
from test_instructions import DETAILS

ROOT = "/relationships/"+str(demo_id(1))


def test_audit_scope_and_cursor(flow):
    first = flow(path=ROOT+"/audit?limit=1")
    contract_check("AuditEventPage",first)
    second = flow("EXPORTER",ROOT+"/audit?cursor="+first["next_cursor"])
    assert {row["action"] for row in first["items"]+second["items"]} == {
        "INITIAL_AUTHORIZATION", "INITIAL_ACCEPTANCE"}
    assert second["next_cursor"] is None
    flow(path=ROOT+"/audit?cursor="+str(uuid4()),status=422)
    flow(path="/relationships/"+str(uuid4())+"/audit",status=404)


@pytest.fixture
def flow(registry_db,signed,monkeypatch):
    db = registry_db
    users = {r["organization_type"]:r["user_id"] for r in db.execute(
        "SELECT organization_type,user_id FROM memberships JOIN organizations ON organizations.id=organization_id")}
    db.execute("SET LOCAL ROLE paytwin_app")
    monkeypatch.setitem(app.dependency_overrides,auth.connection,lambda:db)
    with TestClient(app) as client:
        def call(role="BUYER",path=ROOT,body=None,status=200,key=None):
            headers = signed(users[role])
            if body is not None and path.startswith("/transactions/") and path.count("/")==2:
                headers["Idempotency-Key"]=key or str(uuid4())
                response=client.patch(path,headers=headers,json=body)
            elif body is None:
                response=client.get(path,headers=headers)
            else:
                headers["Idempotency-Key"]=key or str(uuid4())
                response=client.post(path,headers=headers,json=body)
            assert response.status_code==status,response.text
            return response.json()
        yield call


def propose(call,role="BUYER",name="Bank B"):
    r=call()
    body=dict(expected_relationship_revision=r["revision"],base_version_id=r["agreed_version"]["id"],
              reviewed_fields=dict(DETAILS,bank_name=name),extraction_run_id=None)
    c=call(role,ROOT+"/changes",body)
    contract_check("Change",c)
    return c


def decision(call,c):
    v=c["proposed_version"]
    return dict(expected_relationship_revision=call()["revision"],expected_request_revision=c["revision"],
                proposed_version_id=v["id"],proposed_fingerprint=v["fingerprint"])


def recovery(call):
    r=call()
    return dict(expected_relationship_revision=r["revision"],expected_agreement_epoch=r["agreement_epoch"],
                instruction_version_id=r["agreed_version"]["id"],instruction_fingerprint=r["agreed_version"]["fingerprint"])


KEEP=ROOT+"/keep-current-confirmations"


def test_agreement(flow,registry_db):
    call=flow
    c=propose(call)
    path="/changes/"+c["id"]
    assert not call()["review_hold"]
    body=decision(call,c)
    call("BUYER",path+"/authorize",body,403)
    call("EXPORTER",path+"/authorize",dict(body,proposed_fingerprint="a"*64),409)
    a=call("EXPORTER",path+"/authorize",body,key="same")
    assert call("EXPORTER",path+"/authorize",body,key="same")==a
    assert call()["agreement_epoch"]==2 and call()["review_hold"]
    call("BUYER",KEEP,recovery(call),409)
    b=decision(call,a)
    call("BUYER",path+"/accept",dict(b,expected_request_revision=1),409)
    final=call("BUYER",path+"/accept",b)
    contract_check("Change",final)
    assert final["status"]=="AGREED" and len(final["decisions"])==2
    call("BUYER",path+"/reject",b,409)
    r=call()
    assert r["agreed_version"]["version_no"]==2 and not r["review_hold"] and r["agreement_epoch"]==2
    assert registry_db.execute("SELECT count(*) FROM notification_outbox").fetchone()["count"]==5
    assert registry_db.execute("SELECT count(*) FROM notifications").fetchone()["count"]==5


@pytest.mark.parametrize("outcome",["reject","expire"])
def test_recovery(flow,registry_db,outcome):
    call=flow
    c=propose(call)
    path="/changes/"+c["id"]
    a=call("EXPORTER",path+"/authorize",decision(call,c))
    body=decision(call,a)
    if outcome=="expire":
        registry_db.execute("RESET ROLE")
        registry_db.execute("UPDATE change_requests SET expires_at=now()-interval '1 hour'")
        registry_db.execute("SET LOCAL ROLE paytwin_app")
        call("BUYER",path+"/accept",body,409)
        assert call("BUYER",path)["status"]=="EXPIRED"
    else:
        call("BUYER",path+"/reject",body)
    assert call()["review_hold"]
    first=call("BUYER",KEEP,recovery(call))
    assert first["review_hold"] and "keep_current" not in first["allowed_actions"]
    call("BUYER",KEEP,recovery(call),409)
    result=call("EXPORTER",KEEP,recovery(call))
    assert not result["review_hold"] and result["agreement_epoch"]==2
    assert result["agreed_version"]["version_no"]==1
    assert registry_db.execute("SELECT max(agreement_epoch) AS epoch FROM attestations").fetchone()["epoch"]==1


def test_cancel_deny_and_rollback(flow,registry_db,monkeypatch):
    c=propose(flow)
    path="/changes/"+c["id"]
    flow("EXPORTER",path+"/cancel",decision(flow,c),403)
    flow("BUYER",path+"/cancel",decision(flow,c))
    c=propose(flow)
    flow("EXPORTER","/changes/"+c["id"]+"/deny",decision(flow,c))
    assert flow()["agreement_epoch"]==1 and not flow()["review_hold"]
    def fail(*args):
        raise RuntimeError("outbox failed")
    monkeypatch.setattr(changes,"event",fail)
    with pytest.raises(RuntimeError):
        propose(flow)
    assert not flow()["pending_change"]
    assert registry_db.execute("SELECT count(*) FROM instruction_versions").fetchone()["count"]==3


def test_expiry_sweep_and_replacement(flow,registry_db):
    from expire_changes import sweep
    db=registry_db
    c=propose(flow)
    path="/changes/"+c["id"]
    a=flow("EXPORTER",path+"/authorize",decision(flow,c))
    flow("BUYER",path+"/reject",decision(flow,a))
    flow("BUYER",KEEP,recovery(flow))
    new=propose(flow,"EXPORTER","Replacement")
    flow("EXPORTER",KEEP,recovery(flow),409)
    flow("EXPORTER","/changes/"+new["id"]+"/authorize",decision(flow,new))
    db.execute("RESET ROLE")
    db.execute("UPDATE change_requests SET expires_at=now()-interval '1 hour'")
    db.execute("SET LOCAL ROLE paytwin_app")
    assert sweep(db)==1 and sweep(db)==0
    assert flow()["agreement_epoch"]==3
    assert flow("EXPORTER",KEEP,recovery(flow))["review_hold"]
    assert not flow("BUYER",KEEP,recovery(flow))["review_hold"]


def test_concurrent_decisions():
    """Clone the disposable local seeded database for a committed two-session race."""
    import os
    import psycopg
    from psycopg import sql
    from psycopg.rows import dict_row
    from threading import Barrier
    from concurrent.futures import ThreadPoolExecutor
    from fastapi import HTTPException
    port=os.getenv("PAYTWIN_AUTH_TEST_PORT")
    if not port:
        pytest.skip("local seeded PostgreSQL required")
    name="race_"+uuid4().hex
    opts=dict(host="127.0.0.1",port=int(port),user="postgres",row_factory=dict_row)
    with psycopg.connect(**opts,dbname="template1",autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {} TEMPLATE postgres").format(sql.Identifier(name)))
        try:
            with psycopg.connect(**opts,dbname=name) as db:
                db.execute("SET LOCAL search_path=paytwin,pg_catalog")
                users={r["organization_type"]:r for r in db.execute(
                    "SELECT user_id AS id,organization_id,organization_type FROM memberships JOIN organizations ON organizations.id=organization_id")}
                proposal=changes.Proposal(expected_relationship_revision=1,base_version_id=demo_id(11),
                    reviewed_fields=dict(DETAILS,bank_name="Race Bank"),extraction_run_id=None)
                c=changes.submit(demo_id(1),proposal,"submit",users["BUYER"],db)
                cid=changes.UUID(c["id"])
                v=c["proposed_version"]
                body=changes.Decision(expected_relationship_revision=2,expected_request_revision=1,
                    proposed_version_id=v["id"],proposed_fingerprint=v["fingerprint"])
                changes.decide(cid,"authorize",body,"auth",users["EXPORTER"],db)
            barrier=Barrier(2)
            body=body.model_copy(update=dict(expected_relationship_revision=3,expected_request_revision=2))
            def race(action):
                try:
                    with psycopg.connect(**opts,dbname=name) as db:
                        db.execute("SET LOCAL search_path=paytwin,pg_catalog")
                        db.execute("SET LOCAL ROLE paytwin_app")
                        barrier.wait(timeout=5)
                        changes.decide(cid,action,body,action,users["BUYER"],db)
                    return 200
                except HTTPException as exc:
                    return exc.status_code
            with ThreadPoolExecutor(2) as pool:
                assert sorted(pool.map(race,["accept","reject"]))==[200,409]
            with psycopg.connect(**opts,dbname=name) as db:
                assert db.execute("SELECT count(*) FROM paytwin.decisions").fetchone()["count"]==2
        finally:
            admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))
