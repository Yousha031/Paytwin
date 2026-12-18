from uuid import uuid4
import httpx
from mail_worker import deliver
import pytest
from fastapi.testclient import TestClient
from app.main import app
from mail_worker import MailSettings,claim,message,process,MAX_ATTEMPTS
from test_changes import flow,propose,decision
from test_registry import registry_db,contract_check
from test_auth import signed


def test_outage_and_read_isolation(flow,registry_db,signed):
    db=registry_db
    c=propose(flow)
    path="/changes/"+c["id"]
    users={r["organization_type"]:r["user_id"] for r in db.execute(
        "SELECT organization_type,user_id FROM memberships JOIN organizations ON organizations.id=organization_id")}
    def fail(config,job):
        assert job["address"].endswith("@example.invalid")
        raise TimeoutError("private details")
    for i in range(MAX_ATTEMPTS):
        assert process(db,None,fail)
        assert not process(db,None,fail)
        db.execute("UPDATE notification_outbox SET next_attempt_at=now()")
    row=db.execute("SELECT attempts,last_error FROM notification_outbox").fetchone()
    assert row=={"attempts":5,"last_error":"TimeoutError"}
    assert flow(path=path)["notification_summary"]["failed"]==1
    assert flow(path="/notifications")["unread_count"]==0
    inbox=flow("EXPORTER","/notifications")
    contract_check("NotificationPage",inbox)
    assert inbox["unread_count"]==1 and inbox["items"][0]["delivery_status"]=="failed"
    item="/notifications/"+inbox["items"][0]["id"]
    with TestClient(app) as client:
        def read(role):
            return client.patch(item,headers={**signed(users[role]),"Idempotency-Key":"read"},json={"read":"READ"})
        assert read("BUYER").status_code==404
        first=read("EXPORTER")
        assert first.status_code==200 and first.json()["read_at"]
        assert read("EXPORTER").json()==first.json()
    assert flow("EXPORTER","/notifications")["unread_count"]==0
    flow("EXPORTER",path+"/authorize",decision(flow,c))
    assert flow("BUYER","/notifications")["unread_count"]==1
    first=flow("EXPORTER","/notifications?limit=1")
    assert first["next_cursor"]
    second=flow("EXPORTER","/notifications?cursor="+first["next_cursor"])
    # Both events can share transaction time. UUID breaks ties, not insertion order.
    pages=first["items"]+second["items"]
    assert len({n["id"] for n in pages})==2
    assert [n["id"] for n in pages if n["read_at"]]==[inbox["items"][0]["id"]]
    assert process(db,None,lambda config,job:"accepted")
    assert flow(path=path)["notification_summary"]["provider_accepted"]==1
    assert claim(db) and not claim(db)
    db.execute("UPDATE notification_outbox SET next_attempt_at=now() WHERE lease_id IS NOT NULL")
    assert claim(db)["attempts"]==1


def test_safe_email():
    cfg=MailSettings(_env_file=None,email_from="sender@example.invalid",workspace_origin="https://demo.example.org")
    job=dict(id=uuid4(),entity_ref=uuid4(),template="BUYER_REPORT",address="recipient@example.invalid",
             account_number="0000123456",link="https://bad.example",token="secret-token")
    msg=message(cfg,job)
    body=msg["textContent"]
    assert "https://demo.example.org/" in body and str(job["entity_ref"]) in body
    assert all(job[k] not in body for k in ("token","link","account_number"))
    cfg.workspace_origin="https://user:password@host.example"
    with pytest.raises(ValueError):
        message(cfg,job)


def test_brevo_delivery(monkeypatch):
    cfg = MailSettings(_env_file=None, email_provider="brevo", brevo_api_key="test-key",
                       email_from="sender@example.invalid", workspace_origin="https://demo.example.org")
    job = dict(entity_ref=uuid4(), template="BUYER_REPORT", address="recipient@example.invalid")
    responses = iter([(201, {"messageId": "accepted-id"}), (429, {}), (201, {})])

    def post(url, **kwargs):
        assert url == "https://api.brevo.com/v3/smtp/email"
        assert kwargs["headers"]["api-key"] == "test-key"
        assert kwargs["follow_redirects"] is False
        assert kwargs["json"]["sender"]["email"] == cfg.email_from
        assert kwargs["json"]["to"] == [{"email": job["address"]}]
        status, data = next(responses)
        return httpx.Response(status, json=data, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", post)
    assert deliver(cfg, job) == "accepted-id"
    with pytest.raises(httpx.HTTPStatusError):
        deliver(cfg, job)
    with pytest.raises(ValueError, match="acceptance"):
        deliver(cfg, job)
    with pytest.raises(ValueError, match="BREVO_API_KEY"):
        deliver(MailSettings(_env_file=None, brevo_api_key=""), job)
