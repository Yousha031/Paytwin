import hashlib
import json
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from psycopg.types.json import Jsonb
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .auth import connection, representative, relationships
from .extraction import extract
from .instructions import CompleteDetails, fingerprint
from .registry import authorized_relationship

router = APIRouter()


class Email(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email_text: str = Field(min_length=1,max_length=20000)
    relationship_id: UUID | None = None

    @field_validator("email_text")
    @classmethod
    def usable(cls,value):
        if not value.strip() or "\x00" in value:
            raise ValueError("Invalid email")
        return value


class Correction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reviewed_fields: CompleteDetails


def once(db,actor,path,key,body,execute,method="POST"):
    digest = hashlib.sha256(json.dumps(body.model_dump(mode="json"),sort_keys=True).encode()).hexdigest()
    params = (actor["id"],method,path,key)
    inserted = db.execute("""INSERT INTO idempotency_records(actor_id,method,path,key,request_hash)
        VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING RETURNING key""",(*params,digest)).fetchone()
    if not inserted:
        previous = db.execute("""SELECT request_hash,stored_result FROM idempotency_records
            WHERE actor_id=%s AND method=%s AND path=%s AND key=%s""",params).fetchone()
        if previous["request_hash"]!=digest:
            raise HTTPException(409,"IDEMPOTENCY_CONFLICT")
        return previous["stored_result"]
    result = execute()
    db.execute("""UPDATE idempotency_records SET stored_result=%s
        WHERE actor_id=%s AND method=%s AND path=%s AND key=%s""",(Jsonb(result),*params))
    return result


key_header = Header(alias="Idempotency-Key",min_length=1,max_length=128)


@router.post("/extractions")
def create(body: Email,key: str=key_header,actor=Depends(representative),db=Depends(connection)):
    rid = body.relationship_id
    if rid is None:
        rows = relationships(db,actor,limit=2)
        if len(rows)!=1:
            raise HTTPException(422)
        rid = rows[0]["id"]
    else:
        authorized_relationship(db,actor,rid)
    def save():
        result = dict(id=str(uuid4()),relationship_id=str(rid),**extract(body.email_text))
        db.execute("""INSERT INTO extraction_runs(id,relationship_id,created_by,raw_email,
            structured_extraction,evidence_spans,provider,model,prompt_version,status)
            VALUES (%s,%s,%s,%s,%s,%s,'groq',%s,%s,%s)""",
            (result["id"],rid,actor["id"],body.email_text,Jsonb(result),Jsonb(result["evidence"]),
             result["model"],result["prompt_version"],result["status"]))
        return result
    return once(db,actor,"/extractions",key,body.model_copy(update={"relationship_id":rid}),save)


def owned(db,actor,id):
    row = db.execute("""SELECT relationship_id,raw_email,structured_extraction,corrected_fields
        FROM extraction_runs WHERE id=%s AND created_by=%s AND structured_extraction IS NOT NULL""",
        (id,actor["id"])).fetchone()
    if not row:
        raise HTTPException(404)
    authorized_relationship(db,actor,row["relationship_id"])
    return row


@router.get("/extractions/{id}")
def read(id: UUID,actor=Depends(representative),db=Depends(connection)):
    row = owned(db,actor,id)
    return dict(**row["structured_extraction"],email_text=row["raw_email"],review=row["corrected_fields"])


@router.post("/extractions/{id}/review")
def review(id: UUID,body: Correction,key: str=key_header,actor=Depends(representative),db=Depends(connection)):
    row = owned(db,actor,id)
    def save():
        original = row["structured_extraction"]["fields"] or {}
        values = body.reviewed_fields.canonical()
        result = dict(reviewed_by=str(actor["id"]),reviewed_at=db.execute(
            "SELECT clock_timestamp() AS ts").fetchone()["ts"].isoformat(),
            reviewed_fields=body.reviewed_fields.model_dump(),canonical_details=values,
            fingerprint=fingerprint(body.reviewed_fields),
            corrected_fields=[k for k,v in values.items() if k!="schema_version" and original.get(k)!=v])
        updated = db.execute("""UPDATE extraction_runs SET corrected_fields=%s
            WHERE id=%s AND corrected_fields IS NULL RETURNING id""",(Jsonb(result),id)).fetchone()
        if not updated:
            raise HTTPException(409,"ALREADY_REVIEWED")
        return result
    return once(db,actor,f"/extractions/{id}/review",key,body,save)
