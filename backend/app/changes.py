"""Relationship-serialized change commands. All writes share the request transaction."""
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .auth import connection, representative
from .instructions import CompleteDetails, compare
from .registry import authorized_relationship, create_snapshot, version_row
from .review import key_header, once, owned

router = APIRouter()
EXPORT = "AWAITING_EXPORTER_AUTHORIZATION"
BUY = "AWAITING_BUYER_ACCEPTANCE"
Revision = Annotated[int, Field(strict=True, ge=1)]
Digest = Annotated[str, Field(pattern="^[a-f0-9]{64}$")]


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_relationship_revision: Revision


class Proposal(Command):
    base_version_id: UUID
    reviewed_fields: CompleteDetails
    extraction_run_id: UUID | None


class Decision(Command):
    expected_request_revision: Revision
    proposed_version_id: UUID
    proposed_fingerprint: Digest


class Recovery(Command):
    instruction_version_id: UUID
    instruction_fingerprint: Digest
    expected_agreement_epoch: Revision


def check(condition, code="STALE_REVISION"):
    if not condition:
        raise HTTPException(409, code)


def event(db, rid, entity, action, actor=None, recipient=None):
    actor = actor or {}
    eid = db.execute("""INSERT INTO audit_events(relationship_id,entity_ref,action,actor_id,organization_id)
        VALUES (%s,%s,%s,%s,%s) RETURNING event_id""",
        (rid,entity,action,actor.get("id"),actor.get("organization_id"))).fetchone()["event_id"]
    db.execute("""WITH recipients AS (
        INSERT INTO notifications(recipient_user_id,event_id,type,entity_ref)
        SELECT m.user_id,%s,%s,%s FROM memberships m JOIN relationships r
        ON m.organization_id IN (r.exporter_org_id,r.buyer_org_id)
        WHERE r.id=%s AND m.active AND m.representative
        AND (%s::uuid IS NULL OR m.organization_id=%s) RETURNING recipient_user_id)
        INSERT INTO notification_outbox(event_id,recipient,template)
        SELECT %s,recipient_user_id,%s FROM recipients""",
        (eid,action,entity,rid,recipient,recipient,eid,action))


def locked(db, actor, rid):
    authorized_relationship(db,actor,rid)
    # A joined FOR UPDATE can lose its match if the pointer changes while waiting.
    row = db.execute("SELECT * FROM relationships WHERE id=%s FOR UPDATE",(rid,)).fetchone()
    if not row:
        raise HTTPException(404)
    row.update(db.execute("SELECT fingerprint,revoked FROM instruction_versions WHERE id=%s",
                          (row["agreed_version_id"],)).fetchone())
    side = "buyer_org_id" if actor["organization_type"]=="BUYER" else "exporter_org_id"
    if row[side]!=actor["organization_id"]:
        raise HTTPException(404)
    return row


def expire(db, rel):
    pending = rel["pending_change_id"]
    if not pending:
        return False
    changed = db.execute("""UPDATE change_requests SET status='EXPIRED',revision=revision+1
        WHERE id=%s AND expires_at<=clock_timestamp() AND status IN (%s,%s) RETURNING id""",
        (pending,EXPORT,BUY)).fetchone()
    if not changed:
        return False
    db.execute("UPDATE relationships SET pending_change_id=NULL,revision=revision+1 WHERE id=%s",(rel["id"],))
    event(db,rel["id"],pending,"EXPIRED")
    return True


def run(db,actor,rid,path,key,body,apply):
    with db.transaction():
        rel = locked(db,actor,rid)
        replay = db.execute("""SELECT 1 FROM idempotency_records WHERE actor_id=%s
            AND method='POST' AND path=%s AND key=%s""",(actor["id"],path,key)).fetchone()
        if not replay and expire(db,rel):
            # A response allows the expiry transaction to commit even on conflict.
            return JSONResponse({"error":{"code":"EXPIRED","message":"Reload the relationship.","field_errors":{}}},409)
        def execute():
            check(body.expected_relationship_revision==rel["revision"])
            return jsonable_encoder(apply(rel))
        return once(db,actor,path,key,body,execute)


def load(db,actor,cid):
    row = db.execute("SELECT * FROM change_requests WHERE id=%s",(cid,)).fetchone()
    if not row:
        raise HTTPException(404)
    authorized_relationship(db,actor,row["relationship_id"])
    return row


def describe(db,actor,cid):
    c = load(db,actor,cid)
    rid = c["relationship_id"]
    base = version_row(db,rid,c["base_version_id"])
    proposed = version_row(db,rid,c["proposed_version_id"])
    proposed.pop("reviewed_details")
    actions = []
    if c["status"]==EXPORT:
        if actor["organization_type"]=="EXPORTER":
            actions.extend(["authorize","deny"])
        if c["created_by"]==actor["id"]:
            actions.append("cancel")
    if c["status"]==BUY and actor["organization_type"]=="BUYER":
        actions.extend(["accept","reject"])
    decisions = db.execute("""SELECT actor_id,organization_id,decision,instruction_version_id AS version_id,
        fingerprint,agreement_epoch,created_at FROM decisions WHERE request_id=%s ORDER BY created_at,id""",(cid,)).fetchall()
    summary = db.execute("""SELECT count(*) FILTER(WHERE delivery_status='queued') AS queued,
        count(*) FILTER(WHERE delivery_status='failed') AS failed,
        count(*) FILTER(WHERE delivery_status='provider_accepted') AS provider_accepted
        FROM notification_outbox JOIN audit_events USING(event_id) WHERE entity_ref=%s""",(cid,)).fetchone()
    return {k:c[k] for k in ("id","relationship_id","base_version_id","source","status","expires_at","revision")} | dict(
        proposed_version=proposed,allowed_actions=actions,decisions=decisions,notification_summary=summary,
        diff=compare(CompleteDetails(**base["canonical_details"]),CompleteDetails(**proposed["canonical_details"])))


@router.post("/relationships/{id}/changes")
def submit(id: UUID, body: Proposal,key: str=key_header,actor=Depends(representative),db=Depends(connection)):
    def apply(rel):
        check(body.base_version_id==rel["agreed_version_id"])
        check(not rel["pending_change_id"],"CHANGE_PENDING")
        if body.extraction_run_id:
            run_row = owned(db,actor,body.extraction_run_id)
            review = run_row["corrected_fields"]
            check(run_row["relationship_id"]==id and review and
                  review["canonical_details"]==body.reviewed_fields.canonical(),"REVIEW_MISMATCH")
            check(not db.execute("SELECT 1 FROM change_requests WHERE extraction_run_id=%s",
                                 (body.extraction_run_id,)).fetchone(),"EXTRACTION_USED")
        v = create_snapshot(db,id,actor["id"],body.reviewed_fields)
        check(v["fingerprint"]!=rel["fingerprint"],"NO_CHANGE")
        source = "BUYER_REPORT" if actor["organization_type"]=="BUYER" else "EXPORTER_PROPOSAL"
        cid = uuid4()
        db.execute("""INSERT INTO change_requests(id,relationship_id,source,created_by,proposed_version_id,
            base_version_id,extraction_run_id,status,expires_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,
            clock_timestamp()+interval '24 hours')""",
            (cid,id,source,actor["id"],v["id"],body.base_version_id,body.extraction_run_id,EXPORT))
        db.execute("UPDATE relationships SET pending_change_id=%s,revision=revision+1 WHERE id=%s",(cid,id))
        event(db,id,cid,source,actor,rel["exporter_org_id"])
        return describe(db,actor,cid)
    return run(db,actor,id,f"/relationships/{id}/changes",key,body,apply)


@router.get("/changes/{id}")
def get_change(id: UUID,actor=Depends(representative),db=Depends(connection)):
    c = load(db,actor,id)
    rel = locked(db,actor,c["relationship_id"])
    expire(db,rel)
    return describe(db,actor,id)


NEXT = {"authorize":BUY,"deny":"DENIED","accept":"AGREED","reject":"REJECTED","cancel":"CANCELLED"}


@router.post("/changes/{id}/{action}")
def decide(id: UUID, action: Literal["authorize","deny","accept","reject","cancel"],body: Decision,
           key: str=key_header,actor=Depends(representative),db=Depends(connection)):
    original = load(db,actor,id)
    rid = original["relationship_id"]
    if action=="cancel":
        if original["created_by"]!=actor["id"]:
            raise HTTPException(403)
    elif actor["organization_type"]!=("BUYER" if action in ("accept","reject") else "EXPORTER"):
        raise HTTPException(403)

    def apply(rel):
        c = db.execute("SELECT * FROM change_requests WHERE id=%s FOR UPDATE",(id,)).fetchone()
        buyer = action in ("accept","reject")
        check(rel["pending_change_id"]==id and c["status"]==(BUY if buyer else EXPORT)
              and c["base_version_id"]==rel["agreed_version_id"]
              and c["revision"]==body.expected_request_revision and c["proposed_version_id"]==body.proposed_version_id)
        v = version_row(db,rid,c["proposed_version_id"])
        check(body.proposed_fingerprint==v["fingerprint"] and not v["revoked"],"VERSION_MISMATCH")
        epoch = rel["agreement_epoch"] + int(action=="authorize")
        if buyer:
            check(rel["review_hold"] and db.execute("""SELECT 1 FROM decisions WHERE request_id=%s
                AND organization_id=%s AND decision='AUTHORIZE' AND fingerprint=%s AND agreement_epoch=%s""",
                (id,rel["exporter_org_id"],v["fingerprint"],epoch)).fetchone(),"AUTHORIZATION_REQUIRED")
        check(db.execute("""UPDATE change_requests SET status=%s,revision=revision+1
            WHERE id=%s AND expires_at>clock_timestamp() RETURNING id""",(NEXT[action],id)).fetchone(),"EXPIRED")
        db.execute("""INSERT INTO decisions(relationship_id,request_id,instruction_version_id,fingerprint,
            actor_id,organization_id,decision,agreement_epoch,resolution_kind)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'REQUEST')""",
            (rid,id,v["id"],v["fingerprint"],actor["id"],actor["organization_id"],action.upper(),epoch))
        if action=="authorize":
            db.execute("""UPDATE relationships SET review_hold=true,hold_reason='AUTHORIZED_CHANGE',
                hold_started_at=clock_timestamp(),agreement_epoch=%s,revision=revision+1 WHERE id=%s""",(epoch,rid))
        elif action=="accept":
            db.execute("""UPDATE relationships SET agreed_version_id=%s,pending_change_id=NULL,review_hold=false,
                hold_reason=NULL,hold_started_at=NULL,revision=revision+1 WHERE id=%s""",(v["id"],rid))
        else:
            db.execute("UPDATE relationships SET pending_change_id=NULL,revision=revision+1 WHERE id=%s",(rid,))
        event(db,rid,id,action.upper(),actor,rel["buyer_org_id"] if action=="deny" else None)
        return describe(db,actor,id)
    return run(db,actor,rid,f"/changes/{id}/{action}",key,body,apply)


@router.post("/relationships/{id}/keep-current-confirmations")
def recover(id: UUID,body: Recovery,key: str=key_header,actor=Depends(representative),db=Depends(connection)):
    def apply(rel):
        check(rel["review_hold"] and not rel["pending_change_id"] and not rel["revoked"],"RECOVERY_BLOCKED")
        check((body.instruction_version_id,body.instruction_fingerprint,body.expected_agreement_epoch)==
              (rel["agreed_version_id"],rel["fingerprint"],rel["agreement_epoch"]))
        binding = (id,body.instruction_version_id,body.instruction_fingerprint,body.expected_agreement_epoch)
        check(db.execute("""INSERT INTO decisions(relationship_id,instruction_version_id,fingerprint,agreement_epoch,
            actor_id,organization_id,decision,resolution_kind) VALUES (%s,%s,%s,%s,%s,%s,'KEEP_CURRENT','KEEP_CURRENT')
            ON CONFLICT DO NOTHING RETURNING id""",(*binding,actor["id"],actor["organization_id"])).fetchone(),"ALREADY_CONFIRMED")
        both = db.execute("""SELECT count(DISTINCT organization_id)=2 AS done FROM decisions
            WHERE relationship_id=%s AND instruction_version_id=%s AND fingerprint=%s AND agreement_epoch=%s
            AND resolution_kind='KEEP_CURRENT' AND organization_id IN (%s,%s)""",
            (*binding,rel["exporter_org_id"],rel["buyer_org_id"])).fetchone()["done"]
        if both:
            db.execute("""UPDATE relationships SET review_hold=false,hold_started_at=NULL,hold_reason=NULL,
                revision=revision+1 WHERE id=%s""",(id,))
        else:
            db.execute("UPDATE relationships SET revision=revision+1 WHERE id=%s",(id,))
        event(db,id,body.instruction_version_id,"HOLD_CLEARED" if both else "KEEP_CURRENT",actor)
        return authorized_relationship(db,actor,id)
    return run(db,actor,id,f"/relationships/{id}/keep-current-confirmations",key,body,apply)
