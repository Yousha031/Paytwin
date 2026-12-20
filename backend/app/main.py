"""Service bootstrap. Business endpoints are defined in contracts/v1."""
from pathlib import Path
import json

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from uuid import UUID
import psycopg
import jwt
from .auth import connection, keys, relationships, representative, settings
from .registry import router as registry_router
from .review import router as review_router
from .changes import router as changes_router
from .notifications import router as notification_router
from .transactions import router as transactions_router
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .rate_limit import ip_requests
app = FastAPI(title="PAYTWIN bootstrap", version="0.1.0", openapi_url=None, docs_url=None, redoc_url=None)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
                   allow_credentials=False, allow_methods=["GET", "POST", "PATCH"],
                   allow_headers=["Authorization", "Content-Type", "Idempotency-Key"])
from .profiles import router as profile_router
app.include_router(profile_router)
app.include_router(registry_router)
app.include_router(review_router)
app.include_router(changes_router)
app.include_router(transactions_router)
app.include_router(notification_router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "paytwin-backend", "phase": "m07"}


@app.get("/ready")
def ready(db=Depends(connection)):
    db.execute("SELECT user_id FROM memberships LIMIT 0")
    if not any(k.algorithm_name == "ES256" for k in keys().get_signing_keys()):
        raise HTTPException(503)
    return health()


@app.exception_handler(HTTPException)
@app.exception_handler(RequestValidationError)
@app.exception_handler(psycopg.Error)
@app.exception_handler(jwt.PyJWTError)
def failure(request, exc):
    status = 422 if isinstance(exc, RequestValidationError) else getattr(exc, "status_code", 503)
    code = {401:"UNAUTHENTICATED",403:"FORBIDDEN",404:"NOT_FOUND",409:"STALE_REVISION",422:"INVALID_INPUT",429:"RATE_LIMITED"}.get(status,"DEPENDENCY_UNAVAILABLE")
    if status == 409 and exc.detail in ("IDEMPOTENCY_CONFLICT","ALREADY_REVIEWED","EXPIRED","NO_CHANGE",
            "CHANGE_PENDING","REVIEW_MISMATCH","EXTRACTION_USED","VERSION_MISMATCH","AUTHORIZATION_REQUIRED",
            "RECOVERY_BLOCKED","ALREADY_CONFIRMED","CONFIRMATION_BLOCKED","PAYMENT_BLOCKED"):
        code = exc.detail
    field_errors = {}
    if isinstance(exc, RequestValidationError):
        for error in exc.errors():
            path = ".".join(str(part) for part in error["loc"] if part != "body")
            field_errors.setdefault(path, []).append("Invalid or missing field.")
    headers = {"Cache-Control":"no-store"}
    if status == 401:
        headers["WWW-Authenticate"] = "Bearer"
    if status == 429:
        headers["Retry-After"] = (exc.headers or {}).get("Retry-After","60")
    return JSONResponse({"error":{"code":code,"message":code.replace("_"," ").lower(),"field_errors":field_errors}},
                        status_code=status,headers=headers)


@app.middleware("http")
async def no_cache(request, call_next):
    if request.method != "OPTIONS" and request.url.path not in ("/health", "/ready"):
        try:
            ip_requests.check(request.client.host if request.client else "unknown")
        except HTTPException as exc:
            response = failure(request, exc)
            origin = request.headers.get("origin")
            if origin in settings.cors_origins:
                response.headers["Access-Control-Allow-Origin"] = origin
                response.headers["Vary"] = "Origin"
            return response
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/me")
def me(actor=Depends(representative)):
    return actor


@app.get("/relationships")
def listing(cursor: str | None = None, limit: int = Query(25,ge=1,le=100),
            actor=Depends(representative), db=Depends(connection)):
    after = None
    if cursor is not None:
        try:
            after = UUID(cursor)
        except ValueError:
            raise HTTPException(422) from None
        if not relationships(db,actor,resource=after):
            raise HTTPException(422)
    rows = relationships(db,actor,after=after,limit=limit+1)
    return {"items":rows[:limit],"next_cursor":str(rows[limit-1]["id"]) if len(rows)>limit else None}


@app.get("/relationships/{id}")
def detail(id: UUID, actor=Depends(representative), db=Depends(connection)):
    rows = relationships(db,actor,resource=id)
    if not rows:
        raise HTTPException(404)
    return rows[0]


@app.get("/openapi.json")
def contract():
    return json.loads((Path(__file__).resolve().parents[2] / "contracts/v1/openapi.json").read_text(encoding="utf-8"))
