"""Invoice confirmation and manual payment reporting."""
from decimal import Decimal
from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, ConfigDict, Field

from .auth import connection, representative
from .changes import Revision, Recovery, Command, check, locked, event
from .registry import version_row
from .review import once, key_header

router = APIRouter()


class Invoice(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    invoice_ref: str = Field(min_length=1,max_length=500,pattern=r"^[^\x00-\x1f]+$")
    amount: str = Field(pattern=r"^([1-9][0-9]{0,14}(\.[0-9]{1,2})?|0\.(0[1-9]|[1-9][0-9]?))$")
    currency: str = Field(pattern="^[A-Z]{3}$")


class Draft(Invoice, Command):
    relationship_id: UUID
    instruction_version_id: UUID


class Edit(Invoice):
    expected_transaction_revision: Revision


class Confirm(Recovery):
    expected_transaction_revision: Revision


class Payment(Command):
    expected_transaction_revision: Revision
    payment_state: Literal["INITIATED","PAID_REPORTED"]


def context(db,actor,tid):
    row = db.execute("SELECT relationship_id FROM transactions WHERE id=%s",(tid,)).fetchone()
    if not row:
        raise HTTPException(404)
    return locked(db,actor,row["relationship_id"])


def snapshot(db,actor,r,tid):
    t = db.execute("""SELECT t.*,clock_timestamp() AS checked_at,
        paytwin.binding(t,v.fingerprint,%s) AS binding FROM transactions t
        JOIN instruction_versions v ON v.id=t.instruction_version_id
        WHERE t.id=%s AND t.relationship_id=%s FOR UPDATE OF t""",
        (r["agreement_epoch"],tid,r["id"])).fetchone()
    if not t:
        raise HTTPException(404)
    v = version_row(db,r["id"],t["instruction_version_id"])
    v.pop("reviewed_details")
    history = db.execute("""SELECT transaction_revision,instruction_version_id,instruction_fingerprint,
        transaction_fingerprint,agreement_epoch,actor_id,organization_id,created_at
        FROM attestations WHERE transaction_id=%s
        ORDER BY transaction_revision,agreement_epoch,created_at,id""",(tid,)).fetchall()
    required = {r["buyer_org_id"],r["exporter_org_id"]}
    valid = {a["organization_id"] for a in history if
             a["transaction_fingerprint"]==t["binding"] and a["transaction_revision"]==t["revision"]
             and a["instruction_version_id"]==v["id"] and a["instruction_fingerprint"]==v["fingerprint"]
             and a["agreement_epoch"]==r["agreement_epoch"]}
    reasons, actions = [], []
    buyer = actor["organization_type"]=="BUYER"
    if t["payment_state"]!="UNPAID":
        status="REVALIDATION_REQUIRED"
        if t["payment_state"]=="INITIATED":
            reasons=["PAYMENT_ALREADY_INITIATED","RECONCILIATION_REQUIRED"]
            if buyer:
                actions.append("report_paid")
        else:
            reasons=["PAYMENT_REPORTED"]
    elif r["review_hold"]:
        status="REVIEW_HOLD"
        reasons=["REVIEW_HOLD"]
    else:
        actions.append("edit")
        if v["id"]!=r["agreed_version_id"]:
            reasons.append("STALE_INSTRUCTION")
            if not r["revoked"]:
                actions.append("rebind")
        if v["revoked"] or r["revoked"]:
            reasons.append("REVOKED_INSTRUCTION")
        if t["currency"]!=v["canonical_details"]["currency"]:
            reasons.append("CURRENCY_MISMATCH")
        if reasons:
            status="REVALIDATION_REQUIRED"
        else:
            if actor["organization_id"] not in valid:
                actions.append("attest")
            if required <= valid:
                status="BOTH_PARTIES_CONFIRMED"
                if buyer:
                    actions.append("report_initiated")
            elif valid:
                status="AWAITING_CONFIRMATIONS"
            elif history:
                status="REVALIDATION_REQUIRED"
                reasons=["STALE_AGREEMENT_EPOCH" if history[-1]["agreement_epoch"]!=r["agreement_epoch"]
                         else "STALE_TRANSACTION_BINDING"]
            else:
                status="DRAFT"
    validation=dict(status=status,reasons=reasons,checked_at=t["checked_at"],
                    agreed_version_id=r["agreed_version_id"],review_hold=r["review_hold"],
                    relationship_revision=r["revision"],transaction_revision=t["revision"],
                    agreement_epoch=r["agreement_epoch"],attestations=history,payment_state=t["payment_state"])
    return {k:t[k] for k in ("id","relationship_id","invoice_ref","currency","revision","payment_state")} | dict(
        amount=str(t["amount"]),instruction_version=v,attestations=history,agreement_epoch=r["agreement_epoch"],
        validation=validation,allowed_actions=actions)


@router.get("/transactions/{id}")
def detail(id:UUID,actor=Depends(representative),db=Depends(connection)):
    return snapshot(db,actor,context(db,actor,id),id)


@router.get("/transactions/{id}/validation")
def validate(id:UUID,actor=Depends(representative),db=Depends(connection)):
    return detail(id,actor,db)["validation"]


@router.get("/relationships/{id}/transactions")
def listing(id:UUID,cursor:UUID|None=None,limit:int=Query(25,ge=1,le=100),
            actor=Depends(representative),db=Depends(connection)):
    r=locked(db,actor,id)
    if cursor and not db.execute("SELECT 1 FROM transactions WHERE relationship_id=%s AND id=%s",(id,cursor)).fetchone():
        raise HTTPException(422)
    rows=db.execute("""SELECT id FROM transactions WHERE relationship_id=%s AND
        (%s::uuid IS NULL OR id>%s) ORDER BY id LIMIT %s""",(id,cursor,cursor,limit+1)).fetchall()
    return dict(items=[snapshot(db,actor,r,row["id"]) for row in rows[:limit]],
                next_cursor=str(rows[limit-1]["id"]) if len(rows)>limit else None)


def currency(db,r,code):
    agreed=version_row(db,r["id"],r["agreed_version_id"])
    if agreed["canonical_details"]["currency"]!=code:
        raise HTTPException(422)


@router.post("/transactions")
def create(body:Draft,key:str=key_header,actor=Depends(representative),db=Depends(connection)):
    with db.transaction():
        r=locked(db,actor,body.relationship_id)
        def save():
            check(r["revision"]==body.expected_relationship_revision and r["agreed_version_id"]==body.instruction_version_id)
            check(not r["review_hold"] and not r["revoked"],"CONFIRMATION_BLOCKED")
            currency(db,r,body.currency)
            tid=uuid4()
            db.execute("""INSERT INTO transactions(id,relationship_id,invoice_ref,amount,currency,
                instruction_version_id,payment_state) VALUES (%s,%s,%s,%s,%s,%s,'UNPAID')""",
                (tid,r["id"],body.invoice_ref,body.amount,body.currency,r["agreed_version_id"]))
            event(db,r["id"],tid,"TRANSACTION_CREATED",actor)
            return jsonable_encoder(snapshot(db,actor,r,tid))
        return once(db,actor,"/transactions",key,body,save)


def mutate(db,actor,tid,key,body,action):
    with db.transaction():
        r=context(db,actor,tid)
        def save():
            t=snapshot(db,actor,r,tid)
            check(t["revision"]==body.expected_transaction_revision)
            if isinstance(body,Command):
                check(r["revision"]==body.expected_relationship_revision)
            if isinstance(body,Confirm):
                check((body.instruction_version_id,body.instruction_fingerprint,body.expected_agreement_epoch)==
                      (r["agreed_version_id"],r["fingerprint"],r["agreement_epoch"]),"VERSION_MISMATCH")
            permitted=t["allowed_actions"]
            if action=="payment-state":
                if actor["organization_type"]!="BUYER":
                    raise HTTPException(403)
                target=body.payment_state
                check(("report_initiated" if target=="INITIATED" else "report_paid") in permitted,"PAYMENT_BLOCKED")
                db.execute("UPDATE transactions SET payment_state=%s WHERE id=%s",(target,tid))
                label=target
                if target=="PAID_REPORTED" and (r["review_hold"] or r["agreed_version_id"]!=t["instruction_version"]["id"]
                    or any(a["agreement_epoch"]!=r["agreement_epoch"] for a in t["attestations"] if a["transaction_revision"]==t["revision"])):
                    label="PAID_REPORTED_RECONCILIATION_REQUIRED"
            elif action=="edit":
                check("edit" in permitted,"CONFIRMATION_BLOCKED")
                currency(db,r,body.currency)
                check((body.invoice_ref,Decimal(body.amount),body.currency)!=
                      (t["invoice_ref"],Decimal(t["amount"]),t["currency"]),"NO_CHANGE")
                db.execute("""UPDATE transactions SET invoice_ref=%s,amount=%s,currency=%s,
                    revision=revision+1 WHERE id=%s""",(body.invoice_ref,body.amount,body.currency,tid))
                label="TRANSACTION_EDITED"
            elif action=="rebind":
                check("rebind" in permitted,"CONFIRMATION_BLOCKED")
                currency(db,r,t["currency"])
                db.execute("UPDATE transactions SET instruction_version_id=%s,revision=revision+1 WHERE id=%s",
                           (r["agreed_version_id"],tid))
                label="TRANSACTION_REBOUND"
            else:
                check("attest" in permitted,"CONFIRMATION_BLOCKED")
                db.execute("""INSERT INTO attestations(relationship_id,transaction_id,transaction_revision,
                    instruction_version_id,instruction_fingerprint,agreement_epoch,actor_id,organization_id)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",(r["id"],tid,t["revision"],r["agreed_version_id"],
                    r["fingerprint"],r["agreement_epoch"],actor["id"],actor["organization_id"]))
                label="TRANSACTION_ATTESTED"
            event(db,r["id"],tid,label,actor)
            return jsonable_encoder(snapshot(db,actor,r,tid))
        path=f"/transactions/{tid}" + ("" if action=="edit" else "/"+action)
        return once(db,actor,path,key,body,save,method="PATCH" if action=="edit" else "POST")


@router.patch("/transactions/{id}")
def edit(id:UUID,body:Edit,key:str=key_header,actor=Depends(representative),db=Depends(connection)):
    return mutate(db,actor,id,key,body,"edit")


@router.post("/transactions/{id}/payment-state")
def report(id:UUID,body:Payment,key:str=key_header,actor=Depends(representative),db=Depends(connection)):
    return mutate(db,actor,id,key,body,"payment-state")


@router.post("/transactions/{id}/{action}")
def confirm(id:UUID,action:Literal["attestations","rebind"],body:Confirm,key:str=key_header,
            actor=Depends(representative),db=Depends(connection)):
    return mutate(db,actor,id,key,body,action)
