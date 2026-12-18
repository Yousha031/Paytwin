"""Owner's loopback-only sign-up helper. Never mounted by app.main."""
from uuid import uuid4

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, ConfigDict, SecretStr

from app.auth import identity
from database import insert_sample_pair


class Pair(BaseModel):
    model_config = ConfigDict(extra="forbid")
    buyer_token: SecretStr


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


def enable(app, connect):
    @app.post("/local/signup/pair",include_in_schema=False)
    def pair(request:Request, body:Pair, exporter=Depends(identity)):
        if (request.headers.get("origin")!="http://localhost:5174" or
                request.url.hostname!="127.0.0.1" or request.client.host!="127.0.0.1"):
            raise HTTPException(403)
        buyer=identity(HTTPAuthorizationCredentials(scheme="Bearer", credentials=body.buyer_token.get_secret_value()))
        with connect() as db:
            return {"relationship_id":str(link(db,exporter,buyer))}
