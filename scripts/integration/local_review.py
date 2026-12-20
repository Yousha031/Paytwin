"""Local auth double for the temporary review cluster only."""
import time
import hashlib
import secrets
import threading
from types import SimpleNamespace


def build(opts):
    import jwt
    import psycopg
    from psycopg.rows import dict_row
    from cryptography.hazmat.primitives.asymmetric import ec
    from fastapi import FastAPI, HTTPException, Depends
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
                          allow_methods=["GET","POST","PATCH","PUT"], allow_headers=["*"])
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
    from local_signup import enable
    enable(app,lambda:psycopg.connect(**opts))
    rows_emails = {row["email"] for row in rows}
    passwords = {}
    lock = threading.Lock()

    def digest(password,salt):
        return hashlib.pbkdf2_hmac("sha256",password.encode(),salt,600000)

    @review.post("/auth/v1/signup")
    def register(body:dict):
        email=str(body.get("email","")).strip().lower()
        password=str(body.get("password",""))
        if "@" not in email or not 12<=len(password)<=128 or len(email)>254:
            raise HTTPException(400)
        with lock:
            if email in users or email in rows_emails:
                raise HTTPException(409)
            salt=secrets.token_bytes(16)
            with psycopg.connect(**opts) as db:
                user=str(db.execute("INSERT INTO auth.users(email) VALUES (%s) RETURNING id",(email,)).fetchone()[0])
            passwords[email]=(salt,digest(password,salt))
            users[email]=user
        return {"id":user}

    @review.get("/ready")
    def ready():
        with psycopg.connect(**opts) as db:
            db.execute("SELECT user_id FROM paytwin.memberships LIMIT 0")
        return {"status":"ok","service":"paytwin-backend","phase":"m07"}

    @review.post("/auth/v1/token")
    def sign_in(body: dict):
        email = str(body.get("email","")).strip().lower()
        password=str(body.get("password",""))
        if email not in users:
            raise HTTPException(400)
        if email in passwords:
            salt,expected=passwords[email]
            if not secrets.compare_digest(digest(password,salt),expected):
                raise HTTPException(400)
        elif password!="local-review":
            raise HTTPException(400)
        now = int(time.time())
        claims = dict(sub=users[email], iat=now, exp=now+3600, iss=auth.issuer(),
                      aud="authenticated", role="authenticated")
        token = jwt.encode(claims, signer, algorithm="ES256", headers={"kid":"local"})
        return dict(access_token=token, refresh_token="fictional", expires_in=3600,
                    token_type="bearer", user=dict(id=users[email],email=email,
                    aud="authenticated", role="authenticated", app_metadata={},user_metadata={}))

    @review.put("/auth/v1/user")
    def password_change(body: dict, user=Depends(auth.identity)):
        password = body.get("password")
        if not isinstance(password,str) or not 12 <= len(password) <= 128:
            raise HTTPException(400)
        with lock:
            email = next((k for k,v in users.items() if v == str(user)), None)
            if not email:
                raise HTTPException(403)
            salt = secrets.token_bytes(16)
            passwords[email] = (salt,digest(password,salt))
        return dict(id=str(user),email=email,aud="authenticated",role="authenticated",
                    app_metadata={},user_metadata={})

    @review.post("/auth/v1/logout", status_code=204)
    def logout():
        pass

    review.mount("/", app)
    return review
