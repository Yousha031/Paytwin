"""Local auth double for the temporary review cluster only."""
import time
from types import SimpleNamespace


def build(opts):
    import jwt
    import psycopg
    from psycopg.rows import dict_row
    from cryptography.hazmat.primitives.asymmetric import ec
    from fastapi import FastAPI, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import SecretStr
    from app import auth
    from app.main import app

    auth.settings.ai_api_key = SecretStr("")
    auth.settings.app_database_url = SecretStr("")
    auth.settings.supabase_url = "https://local-review.invalid"
    signer = ec.generate_private_key(ec.SECP256R1())
    auth.keys = lambda: SimpleNamespace(get_signing_key=lambda kid: SimpleNamespace(key=signer.public_key()))
    review = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    review.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5174"],
                          allow_methods=["GET","POST","PATCH"], allow_headers=["*"])
    with psycopg.connect(**opts, row_factory=dict_row) as db:
        rows = db.execute("""SELECT o.organization_type, m.user_id, u.email FROM paytwin.memberships m
            JOIN paytwin.organizations o ON o.id=m.organization_id JOIN auth.users u ON u.id=m.user_id""").fetchall()
        if len(rows)!=2 or {r["email"] for r in rows}!={"a@example.invalid","b@example.invalid"}:
            raise SystemExit("Expected the two fictional local test identities only")
        users = {r["organization_type"].lower()+"@example.invalid": str(r["user_id"]) for r in rows}

    def connection():
        with psycopg.connect(**opts, row_factory=dict_row) as db:
            db.execute("SET LOCAL ROLE paytwin_app")
            db.execute("SET LOCAL search_path=pg_catalog,paytwin")
            yield db

    app.dependency_overrides[auth.connection] = connection

    @review.get("/ready")
    def ready():
        with psycopg.connect(**opts) as db:
            db.execute("SELECT user_id FROM paytwin.memberships LIMIT 0")
        return {"status":"ok","service":"paytwin-backend","phase":"m07"}

    @review.post("/auth/v1/token")
    def sign_in(body: dict):
        email = body.get("email")
        if email not in users or body.get("password")!="local-review":
            raise HTTPException(400)
        now = int(time.time())
        claims = dict(sub=users[email], iat=now, exp=now+3600, iss=auth.issuer(),
                      aud="authenticated", role="authenticated")
        token = jwt.encode(claims, signer, algorithm="ES256", headers={"kid":"local"})
        return dict(access_token=token, refresh_token="fictional", expires_in=3600,
                    token_type="bearer", user=dict(id=users[email],email=email,
                    aud="authenticated", role="authenticated", app_metadata={},user_metadata={}))

    @review.post("/auth/v1/logout", status_code=204)
    def logout():
        pass

    review.mount("/", app)
    return review
