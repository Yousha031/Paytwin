import os
import psycopg
import pytest
from fastapi import HTTPException
from database import demo_id
from local_signup import link


@pytest.mark.skipif(not os.getenv("PAYTWIN_AUTH_TEST_PORT"),reason="requires isolated seeded PostgreSQL")
def test_new_pair_isolation():
    with psycopg.connect(host="127.0.0.1",port=int(os.environ["PAYTWIN_AUTH_TEST_PORT"]),
                         dbname="postgres",user="postgres") as db, db.transaction(force_rollback=True):
        existing=db.execute("SELECT user_id FROM paytwin.memberships WHERE organization_id=%s",(demo_id(4),)).fetchone()[0]
        a,b=[row[0] for row in db.execute("""INSERT INTO auth.users(email)
          VALUES ('new-exporter@example.invalid'),('new-buyer@example.invalid') RETURNING id""")]
        with pytest.raises(HTTPException) as same:
            link(db,a,a)
        assert same.value.status_code==422
        with pytest.raises(HTTPException) as conflict:
            link(db,existing,b)
        assert conflict.value.status_code==409
        db.execute("UPDATE auth.users SET email_confirmed_at=NULL WHERE id=%s",(b,))
        with pytest.raises(HTTPException) as unconfirmed:
            link(db,a,b)
        assert unconfirmed.value.status_code==403
        db.execute("UPDATE auth.users SET email_confirmed_at=now() WHERE id=%s",(b,))
        rid=link(db,a,b)
        assert rid!=demo_id(1) and link(db,a,b)==rid
        assert db.execute("SELECT count(*) FROM paytwin.transactions WHERE relationship_id=%s",(rid,)).fetchone()==(2,)
        assert db.execute("SELECT count(*) FROM paytwin.relationships").fetchone()==(2,)
        with pytest.raises(HTTPException):
            link(db,b,a)
        db.execute("SET CONSTRAINTS ALL IMMEDIATE")


@pytest.mark.skipif(not os.getenv("PAYTWIN_AUTH_TEST_PORT"),reason="requires isolated seeded PostgreSQL")
def test_buyer_invitation():
    from local_signup import exchange, Invitation
    with psycopg.connect(host="127.0.0.1",port=int(os.environ["PAYTWIN_AUTH_TEST_PORT"]),
                         dbname="postgres",user="postgres") as db, db.transaction(force_rollback=True):
        a,b,c=[row[0] for row in db.execute("""INSERT INTO auth.users(email)
          VALUES ('a@test.invalid'),('b@test.invalid'),('c@test.invalid') RETURNING id""")]
        invite=Invitation(role="Buyer",partner="a@test.invalid")
        old=exchange(db,b,invite)["code"]
        code=exchange(db,b,invite)["code"]
        accept=Invitation(role="Exporter",partner="b@test.invalid",code=code)
        for user,changes in [(a,{"code":old}),(c,{}),(a,{"role":"Buyer"})]:
            with pytest.raises(HTTPException) as err:
                exchange(db,user,accept.model_copy(update=changes))
            assert err.value.status_code==403
        rid=exchange(db,a,accept)["relationship_id"]
        assert str(link(db,a,b))==rid
        with pytest.raises(HTTPException):
            exchange(db,a,accept)
