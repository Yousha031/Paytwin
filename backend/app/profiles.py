from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field
from .auth import connection, representative

router = APIRouter()


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    full_name: str = Field(max_length=100)
    phone: str = Field(max_length=40)
    company: str = Field(min_length=1, max_length=150)
    address: str = Field(max_length=400)
    photo: str = Field(max_length=150000, pattern=r"^(data:image/jpeg;base64,[A-Za-z0-9+/]+=*)?$")


@router.get("/me/profile")
def profile(actor=Depends(representative), db=Depends(connection)):
    details = db.execute("""SELECT full_name, phone, company, address, photo
        FROM profiles WHERE user_id=%s""", (actor["id"],)).fetchone()
    partners = db.execute("""SELECT DISTINCT o.id, o.organization_type,
        coalesce(p.company,o.name) AS company FROM relationships r
        JOIN organizations o ON o.id IN (r.exporter_org_id,r.buyer_org_id)
        LEFT JOIN memberships m ON m.organization_id=o.id AND m.active AND m.representative
        LEFT JOIN profiles p ON p.user_id=m.user_id
        WHERE %s IN (r.exporter_org_id,r.buyer_org_id) AND o.id<>%s""",
        (actor["organization_id"],actor["organization_id"])).fetchall()
    receipt = db.execute("""SELECT sent,accepted_at,archived FROM invitation_receipts
        WHERE user_id=%s""",(actor["id"],)).fetchone()
    return {"details": details, "partners": partners, "receipt":receipt}


@router.patch("/me/profile/invitation")
def archive(archived: bool, actor=Depends(representative), db=Depends(connection)):
    db.execute("UPDATE invitation_receipts SET archived=%s WHERE user_id=%s",
               (archived,actor["id"]))
    return {"archived":archived}


@router.patch("/me/profile")
def save(body: Profile, actor=Depends(representative), db=Depends(connection)):
    db.execute("""INSERT INTO profiles(user_id,full_name,phone,company,address,photo)
        VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT(user_id) DO UPDATE SET
        full_name=excluded.full_name,phone=excluded.phone,company=excluded.company,
        address=excluded.address,photo=excluded.photo""",
        (actor["id"],body.full_name,body.phone,body.company,body.address,body.photo))
    return body
