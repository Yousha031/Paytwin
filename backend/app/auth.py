"""Supabase identity verification and database-backed authorization."""
from functools import lru_cache
from pathlib import Path
from uuid import UUID

import jwt
import psycopg
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from psycopg.rows import dict_row
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from .rate_limit import user_requests


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[1] / ".env", extra="ignore")
    cors_origins: list[str] = ["http://localhost:5174"]
    supabase_url: str = ""
    app_database_url: SecretStr = SecretStr("")
    ai_api_key: SecretStr = SecretStr("")
    ai_api_base_url: str = "https://api.groq.com/openai/v1"
    ai_model: str = "openai/gpt-oss-120b"


settings = Settings()
bearer = HTTPBearer(auto_error=False)


def issuer():
    if not settings.supabase_url.startswith("https://"):
        raise HTTPException(503)
    return settings.supabase_url.rstrip("/") + "/auth/v1"


@lru_cache(maxsize=1)
def keys():
    return jwt.PyJWKClient(issuer() + "/.well-known/jwks.json", timeout=5, lifespan=300)


def identity(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if not credentials:
        raise HTTPException(401)
    token = credentials.credentials
    try:
        header = jwt.get_unverified_header(token)
        if header.get("alg") != "ES256" or not isinstance(header.get("kid"), str):
            raise HTTPException(401)
        key = keys().get_signing_key(header["kid"])
        claims = jwt.decode(token, key.key, algorithms=["ES256"], issuer=issuer(),
                            audience="authenticated", options={"require": ["exp","sub","iat","role"]})
        if claims["role"] != "authenticated" or claims.get("is_anonymous"):
            raise HTTPException(401)
        user = UUID(claims["sub"])
        user_requests.check(str(user))
        return user
    except jwt.exceptions.PyJWKClientConnectionError:
        raise HTTPException(503) from None
    except (jwt.PyJWTError, ValueError, TypeError, AttributeError):
        raise HTTPException(401) from None


def connection():
    url = settings.app_database_url.get_secret_value()
    if not url:
        raise HTTPException(503)
    with psycopg.connect(url, sslmode="require", connect_timeout=5, row_factory=dict_row) as db:
        db.execute("SET LOCAL ROLE paytwin_app")
        db.execute("SET LOCAL search_path=pg_catalog,paytwin")
        yield db


def representative(user=Depends(identity), db=Depends(connection)):
    actor = db.execute("""SELECT m.user_id AS id,m.organization_id,o.organization_type,o.name AS display_name
        FROM memberships m JOIN organizations o ON o.id=m.organization_id
        WHERE m.user_id=%s AND m.active AND m.representative""", (user,)).fetchone()
    if not actor:
        raise HTTPException(403)
    return actor


def require_role(role):
    def check(actor=Depends(representative)):
        if actor["organization_type"] != role:
            raise HTTPException(403)
        return actor
    return check


def relationships(db, actor, *, resource=None, after=None, limit=1):
    # Only a fixed column name is interpolated. The role comes from membership.
    side = {"EXPORTER":"exporter_org_id","BUYER":"buyer_org_id"}[actor["organization_type"]]
    rows = db.execute(f"""SELECT r.id,r.exporter_org_id,r.buyer_org_id,
        r.pending_change_id AS pending_change,r.review_hold,r.hold_reason,r.agreement_epoch,r.revision,
        jsonb_build_object('id',v.id,'relationship_id',v.relationship_id,'version_no',v.version_no,
          'canonical_details',v.canonical_details,'fingerprint',v.fingerprint,
          'created_by',v.created_by,'created_at',v.created_at,'revoked',v.revoked) AS agreed_version,
        CASE WHEN r.pending_change_id IS NOT NULL THEN ARRAY[]::text[]
          WHEN r.review_hold AND NOT v.revoked AND NOT EXISTS (
            SELECT FROM decisions d WHERE d.relationship_id=r.id AND d.resolution_kind='KEEP_CURRENT'
            AND d.agreement_epoch=r.agreement_epoch AND d.instruction_version_id=v.id AND d.organization_id=%s)
          THEN ARRAY['create_change','keep_current'] ELSE ARRAY['create_change'] END AS allowed_actions
        FROM relationships r JOIN instruction_versions v ON v.id=r.agreed_version_id
        WHERE r.{side}=%s AND (%s::uuid IS NULL OR r.id=%s)
        AND (%s::uuid IS NULL OR r.id>%s) ORDER BY r.id LIMIT %s""",
        (actor["organization_id"],actor["organization_id"],resource,resource,after,after,limit)).fetchall()
    for row in rows:
        if not row["review_hold"] and not row["agreed_version"]["revoked"]:
            row["allowed_actions"].append("create_transaction")
    return rows
