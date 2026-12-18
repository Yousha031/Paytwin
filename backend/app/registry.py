"""Tenant-scoped version reads and an internal snapshot writer for M05."""
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from psycopg.types.json import Jsonb
from uuid import UUID

from .auth import connection, representative, relationships
from .instructions import CompleteDetails, ReviewedDetails, fingerprint, masked, preview, compare

router = APIRouter()


def authorized_relationship(db, actor, relationship_id):
    rows = relationships(db, actor, resource=relationship_id)
    if not rows:
        raise HTTPException(404)
    return rows[0]


@router.get("/relationships/{id}/audit")
def audit(id: UUID, cursor: UUID | None = None, limit: int = Query(25, ge=1, le=100),
          actor=Depends(representative), db=Depends(connection)):
    authorized_relationship(db, actor, id)
    params = [id]
    after = ""
    if cursor:
        anchor = db.execute("SELECT created_at FROM audit_events WHERE relationship_id=%s AND event_id=%s",
                            (id, cursor)).fetchone()
        if not anchor:
            raise HTTPException(422)
        after = " AND (created_at,event_id)<(%s,%s)"
        params.extend([anchor["created_at"], cursor])
    rows = db.execute("""SELECT event_id AS id,actor_id,organization_id,action,entity_ref,created_at
        FROM audit_events WHERE relationship_id=%s""" + after +
        " ORDER BY created_at DESC,event_id DESC LIMIT %s", [*params, limit+1]).fetchall()
    return {"items": rows[:limit], "next_cursor": str(rows[limit-1]["id"]) if len(rows)>limit else None}


def version_row(db, relationship_id, version_id):
    row = db.execute("""SELECT id,relationship_id,version_no,canonical_details,
        reviewed_details,fingerprint,created_by,created_at,revoked FROM instruction_versions
        WHERE relationship_id=%s AND id=%s""", (relationship_id, version_id)).fetchone()
    if not row:
        raise HTTPException(404)
    return row


def history(db, relationship_id, version):
    # Initial V1 has audit decisions, subsequent approvals live in decisions.
    return db.execute("""SELECT actor_id,organization_id,decision,created_at FROM decisions
        WHERE relationship_id=%s AND instruction_version_id=%s
        UNION ALL
        SELECT actor_id,organization_id,action AS decision,created_at FROM audit_events
        WHERE relationship_id=%s AND entity_ref=%s AND action IN ('INITIAL_AUTHORIZATION','INITIAL_ACCEPTANCE')
        ORDER BY created_at,organization_id,decision""", (relationship_id,version,relationship_id,version)).fetchall()


def summary(db, row, current):
    events = history(db, row["relationship_id"], row["id"])
    authorizations = [e for e in events if e["decision"] in ("AUTHORIZE","INITIAL_AUTHORIZATION")]
    agreements = [e for e in events if e["decision"] in ("ACCEPT","INITIAL_ACCEPTANCE")]
    return {"id":row["id"],"relationship_id":row["relationship_id"],"version_no":row["version_no"],
            "fingerprint":row["fingerprint"],"created_by":row["created_by"],"created_at":row["created_at"],
            "masked_details":masked(row["canonical_details"]),
            "status":"CURRENT_AGREED" if row["id"] == current else "PREVIOUSLY_AGREED" if agreements else "PROPOSED",
            "authorizations":authorizations,"agreements":agreements}


class PreviewCommand(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_relationship_revision: int = Field(ge=1, strict=True)
    base_version_id: UUID
    reviewed_fields: ReviewedDetails


@router.post("/relationships/{id}/instruction-preview")
def instruction_preview(id: UUID, command: PreviewCommand, actor=Depends(representative), db=Depends(connection)):
    relationship = authorized_relationship(db, actor, id)
    base = relationship["agreed_version"]
    if relationship["revision"] != command.expected_relationship_revision or UUID(str(base["id"])) != command.base_version_id:
        raise HTTPException(409, detail="STALE_REVISION")
    return {"base_version_id":base["id"],"relationship_revision":relationship["revision"],
            **preview(CompleteDetails(**base["canonical_details"]), command.reviewed_fields)}


@router.get("/relationships/{id}/versions")
def versions(id: UUID, cursor: str | None = None, limit: int = Query(25, ge=1, le=100),
             actor=Depends(representative), db=Depends(connection)):
    relationship = authorized_relationship(db, actor, id)
    after = None
    if cursor is not None:
        try:
            cursor_id = UUID(cursor)
        except ValueError:
            raise HTTPException(422) from None
        row = db.execute("SELECT version_no FROM instruction_versions WHERE relationship_id=%s AND id=%s", (id,cursor_id)).fetchone()
        if not row:
            raise HTTPException(422)
        after = row["version_no"]
    rows = db.execute("""SELECT id,relationship_id,version_no,canonical_details,fingerprint,created_by,created_at
        FROM instruction_versions WHERE relationship_id=%s AND (%s::int IS NULL OR version_no<%s)
        ORDER BY version_no DESC LIMIT %s""", (id,after,after,limit+1)).fetchall()
    return {"items":[summary(db,row,UUID(str(relationship["agreed_version"]["id"]))) for row in rows[:limit]],
            "next_cursor":str(rows[limit-1]["id"]) if len(rows)>limit else None}


@router.get("/relationships/{id}/versions/{version_id}")
def version_detail(id: UUID, version_id: UUID, actor=Depends(representative), db=Depends(connection)):
    relationship = authorized_relationship(db, actor, id)
    row = version_row(db, id, version_id)
    return {**summary(db,row,UUID(str(relationship["agreed_version"]["id"]))),
            "canonical_details":row["canonical_details"],"reviewed_details":row["reviewed_details"],"revoked":row["revoked"]}


@router.get("/relationships/{id}/instruction-diff")
def instruction_diff(id: UUID, before_version_id: UUID, after_version_id: UUID,
                     actor=Depends(representative), db=Depends(connection)):
    authorized_relationship(db, actor, id)
    before = version_row(db,id,before_version_id)
    after = version_row(db,id,after_version_id)
    changes = compare(CompleteDetails(**before["canonical_details"]),CompleteDetails(**after["canonical_details"]))
    return {"before_version_id":before_version_id,"after_version_id":after_version_id,
            "diff":changes,"changed_field_count":len(changes),"missing_fields":[]}


def create_snapshot(db, relationship_id, actor_id, reviewed: CompleteDetails):
    """Caller owns the transaction and attaches this snapshot to its M05 request.

    Relationship lock prevents duplicate version numbers. Snapshot creation leaves
    the agreed pointer, revisions and epoch unchanged. Never commit in this helper.
    """
    row = db.execute("""SELECT r.id FROM relationships r JOIN memberships m
        ON m.organization_id IN (r.exporter_org_id,r.buyer_org_id)
        WHERE r.id=%s AND m.user_id=%s AND m.active AND m.representative
        FOR UPDATE OF r""", (relationship_id,actor_id)).fetchone()
    if not row:
        raise HTTPException(404)
    # Revalidate the object before persisting even if an internal caller used model_construct.
    details = CompleteDetails(**reviewed.model_dump())
    number = db.execute("SELECT coalesce(max(version_no),0)+1 AS number FROM instruction_versions WHERE relationship_id=%s", (relationship_id,)).fetchone()["number"]
    new_id = uuid4()
    db.execute("""INSERT INTO instruction_versions
        (id,relationship_id,version_no,canonical_details,reviewed_details,fingerprint,created_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s)""", (new_id,relationship_id,number,Jsonb(details.canonical()),
                                            Jsonb(details.model_dump()),fingerprint(details),actor_id))
    return version_row(db,relationship_id,new_id)
