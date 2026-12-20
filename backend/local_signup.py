"""Owner's loopback-only sign-up helper. Never mounted by app.main."""
from uuid import uuid4

from fastapi import Depends, HTTPException, Request
from typing import Literal
import hashlib
import secrets
from pydantic import BaseModel, ConfigDict, Field

from app.auth import identity
from database import insert_sample_pair


class Invitation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    role: Literal["Exporter", "Buyer"]
    partner: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+$")
    code: str | None = Field(default=None, min_length=16, max_length=100)


def link(db, exporter, buyer):
    if exporter == buyer:
        raise HTTPException(422, "Use two different accounts.")
    db.execute("SET LOCAL search_path=pg_catalog,paytwin")
    db.execute("SELECT pg_advisory_xact_lock(732001)")
    if not db.execute("""SELECT 1 FROM schema_history WHERE version=1
                         AND demo_database=current_database()""").fetchone():
        raise HTTPException(403, "Only a seeded demo database supports registration.")
    verified = db.execute("""SELECT count(DISTINCT lower(email)) FROM auth.users
        WHERE id IN (%s,%s) AND email_confirmed_at IS NOT NULL AND deleted_at IS NULL""",
        (exporter,buyer)).fetchone()[0]
    if verified != 2:
        raise HTTPException(403, "Confirm both email addresses before linking.")
    existing = db.execute("""SELECT r.id FROM relationships r
        JOIN memberships a ON a.organization_id=r.exporter_org_id
        JOIN memberships b ON b.organization_id=r.buyer_org_id
        WHERE a.user_id=%s AND b.user_id=%s AND a.active AND b.active""",
        (exporter,buyer)).fetchone()
    if existing:
        return existing[0]
    if db.execute("SELECT 1 FROM memberships WHERE user_id IN (%s,%s)",(exporter,buyer)).fetchone():
        raise HTTPException(409, "An account already belongs to another workspace. Use two new addresses.")
    return insert_sample_pair(db, [exporter,buyer], lambda _:uuid4())


def exchange(db, user, body):
    db.execute("SELECT pg_advisory_xact_lock(732001)")
    if not db.execute("""SELECT 1 FROM paytwin.schema_history WHERE version=1
                         AND demo_database=current_database()""").fetchone():
        raise HTTPException(403, "Registration requires a seeded demo database.")
    account = db.execute("""SELECT lower(email) FROM auth.users WHERE id=%s
        AND email_confirmed_at IS NOT NULL AND deleted_at IS NULL""", (user,)).fetchone()
    if not account:
        raise HTTPException(403, "Confirm your email first.")
    partner = body.partner.lower()
    if partner == account[0]:
        raise HTTPException(422, "Enter the other company's email.")
    if db.execute("SELECT 1 FROM paytwin.memberships WHERE user_id=%s", (user,)).fetchone():
        raise HTTPException(409, "You already have a workspace. Return to sign in.")
    db.execute("""CREATE TABLE IF NOT EXISTS paytwin.local_invitations (
        sender uuid PRIMARY KEY, sender_email text NOT NULL, sender_role text NOT NULL,
        recipient text NOT NULL, digest text UNIQUE NOT NULL, expires timestamptz NOT NULL)""")
    code = body.code or secrets.token_urlsafe(24)
    digest = hashlib.sha256(code.encode()).hexdigest()
    if body.code is None:
        db.execute("DELETE FROM paytwin.local_invitations WHERE sender=%s OR expires<=now()", (user,))
        db.execute("""INSERT INTO paytwin.local_invitations VALUES
            (%s,%s,%s,%s,%s,now()+interval '24 hours')""",
            (user, account[0], body.role, partner, digest))
        return {"code": code}
    row = db.execute("""SELECT i.sender FROM paytwin.local_invitations i
        JOIN auth.users u ON u.id=i.sender AND lower(u.email)=i.sender_email
        WHERE digest=%s AND recipient=%s AND sender_email=%s AND sender_role<>%s
        AND expires>now() FOR UPDATE OF i""", (digest, account[0], partner, body.role)).fetchone()
    if not row:
        raise HTTPException(403, "Check the code, both email addresses and your role. The code may have expired.")
    sender = row[0]
    pair = (user, sender) if body.role == "Exporter" else (sender, user)
    relationship = link(db, *pair)
    db.execute("""INSERT INTO paytwin.invitation_receipts(user_id,sent)
        VALUES (%s,true),(%s,false)""",(sender,user))
    db.execute("DELETE FROM paytwin.local_invitations WHERE sender IN (%s,%s)", pair)
    return {"relationship_id": str(relationship)}


def enable(app, connect):
    @app.post("/local/signup/invitations/revoke", include_in_schema=False)
    def revoke(request: Request, user=Depends(identity)):
        if (request.headers.get("origin")!="http://localhost:5174" or
                request.url.hostname!="127.0.0.1" or request.client.host!="127.0.0.1"):
            raise HTTPException(403)
        with connect() as db:
            db.execute("SELECT pg_advisory_xact_lock(732001)")
            if db.execute("SELECT to_regclass('paytwin.local_invitations')").fetchone()[0]:
                db.execute("DELETE FROM paytwin.local_invitations WHERE sender=%s",(user,))
        return {"revoked":True}

    @app.post("/local/signup/invitations", include_in_schema=False)
    def invite(request: Request, body: Invitation, user=Depends(identity)):
        if (request.headers.get("origin")!="http://localhost:5174" or
                request.url.hostname!="127.0.0.1" or request.client.host!="127.0.0.1"):
            raise HTTPException(403)
        with connect() as db:
            result = exchange(db, user, body)
        from fastapi.responses import JSONResponse
        return JSONResponse(result, headers={"Cache-Control":"no-store"})
