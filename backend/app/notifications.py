from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, ConfigDict

from .auth import connection, representative
from .review import key_header, once

router = APIRouter()
INBOX = """SELECT n.id,n.event_id,n.type,n.entity_ref,n.created_at,n.read_at,
    e.relationship_id,o.delivery_status FROM notifications n
    JOIN audit_events e ON e.event_id=n.event_id
    JOIN relationships r ON r.id=e.relationship_id
    JOIN notification_outbox o ON o.event_id=n.event_id AND o.recipient=n.recipient_user_id
    AND o.template=n.type WHERE n.recipient_user_id=%s
    AND %s IN (r.exporter_org_id,r.buyer_org_id)"""


class MarkRead(BaseModel):
    model_config = ConfigDict(extra="forbid")
    read: Literal["READ"]


@router.get("/notifications")
def inbox(cursor: UUID | None=None, limit:int=Query(25,ge=1,le=100),
          actor=Depends(representative),db=Depends(connection)):
    params=(actor["id"],actor["organization_id"])
    after=""
    extra=()
    if cursor:
        anchor=db.execute(INBOX+" AND n.id=%s",(*params,cursor)).fetchone()
        if not anchor:
            raise HTTPException(422)
        after=" AND (n.created_at,n.id)<(%s,%s)"
        extra=(anchor["created_at"],cursor)
    rows=db.execute(INBOX+after+" ORDER BY n.created_at DESC,n.id DESC LIMIT %s",
                    (*params,*extra,limit+1)).fetchall()
    count=db.execute("SELECT count(*) AS total FROM ("+INBOX+" AND n.read_at IS NULL) q",params).fetchone()
    return dict(items=rows[:limit],unread_count=count["total"],
                next_cursor=str(rows[limit-1]["id"]) if len(rows)>limit else None)


@router.patch("/notifications/{id}")
def mark_read(id:UUID,body:MarkRead,key:str=key_header,actor=Depends(representative),db=Depends(connection)):
    params=(actor["id"],actor["organization_id"],id)
    query=INBOX+" AND n.id=%s"
    if not db.execute(query,params).fetchone():
        raise HTTPException(404)
    def save():
        db.execute("""UPDATE notifications SET read_at=clock_timestamp()
            WHERE id=%s AND recipient_user_id=%s AND read_at IS NULL""",(id,actor["id"]))
        return jsonable_encoder(db.execute(query,params).fetchone())
    return once(db,actor,f"/notifications/{id}",key,body,save,method="PATCH")
