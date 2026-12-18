"""Use only a fresh disposable local cluster. All DDL rolls back."""
import os
import pytest
import psycopg
from database import migrate, seed, demo_id


@pytest.mark.skipif(not os.getenv("PAYTWIN_TEST_PORT"), reason="requires isolated PostgreSQL")
def test_postgres():
    with psycopg.connect(host="127.0.0.1",port=int(os.environ["PAYTWIN_TEST_PORT"]),
                         dbname="postgres",user="postgres") as db:
        with db.transaction(force_rollback=True):
            db.execute("""CREATE ROLE anon; CREATE ROLE authenticated; CREATE SCHEMA auth;
                CREATE TABLE auth.users(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), email text, email_confirmed_at timestamptz DEFAULT now(), deleted_at timestamptz);
                INSERT INTO auth.users(email) VALUES ('a@example.invalid'),('b@example.invalid')""")
            migrate(db)
            migrate(db)
            emails = ("a@example.invalid","b@example.invalid")
            with pytest.raises(ValueError):
                seed(db,*emails,reset=True)
            seed(db,*emails)
            seed(db,*emails)
            assert db.execute("SELECT count(*) FROM extraction_runs").fetchone()==(3,)
            assert db.execute("SELECT payment_state,count(*) FROM transactions JOIN attestations ON transaction_id=transactions.id GROUP BY payment_state ORDER BY 1").fetchall()==[("PAID_REPORTED",2),("UNPAID",2)]
            for role in ("anon","authenticated","paytwin_app"):
                with db.transaction(force_rollback=True):
                    db.execute("SET LOCAL ROLE "+role)
                    if role=="paytwin_app":
                        assert db.execute("SELECT count(*) FROM relationships").fetchone()==(1,)
                        queries=["UPDATE paytwin.instruction_versions SET version_no=2","DELETE FROM paytwin.audit_events"]
                    else:
                        queries=["SELECT * FROM paytwin.relationships"]
                    for query in queries:
                        with pytest.raises(psycopg.errors.InsufficientPrivilege), db.transaction():
                            db.execute(query)
            with db.transaction(force_rollback=True):
                db.execute("INSERT INTO organizations VALUES(gen_random_uuid(),'other','BUYER',false)")
                with pytest.raises(ValueError):
                    seed(db,*emails,reset=True)
            db.execute("SET CONSTRAINTS ALL IMMEDIATE")
            db.execute("SET CONSTRAINTS ALL DEFERRED")
            seed(db,*emails,reset=True)
            db.execute("SET CONSTRAINTS ALL IMMEDIATE")
            assert db.execute("SELECT count(*) FROM auth.users").fetchone()==(2,)
            assert db.execute("SELECT agreed_version_id FROM relationships").fetchone()==(demo_id(11),)
            with pytest.raises(psycopg.errors.UniqueViolation), db.transaction():
                db.execute("""INSERT INTO instruction_versions
                    (id,relationship_id,version_no,canonical_details,fingerprint,created_by,created_at,reviewed_details)
                    SELECT gen_random_uuid(),relationship_id,version_no,canonical_details,fingerprint,created_by,created_at,reviewed_details
                    FROM instruction_versions""")
