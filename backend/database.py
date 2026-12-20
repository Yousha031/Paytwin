"""Run with the migration owner. Never expose these operations over HTTP."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from uuid import UUID

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

ROOT = Path(__file__).resolve().parent


def demo_id(n):
    return UUID(f"00000000-0000-4000-8000-{n:012d}")


def migrate(db):
    sql = (ROOT / "migrations/001_core.sql").read_text(encoding="utf8")
    digest = hashlib.sha256(sql.encode()).hexdigest()
    db.execute("SELECT pg_advisory_xact_lock(732001)")
    if db.execute("SELECT to_regclass('paytwin.schema_history')").fetchone()[0]:
        if db.execute("SELECT digest FROM paytwin.schema_history WHERE version=1").fetchone() != (digest,):
            raise ValueError("Migration checksum mismatch")
    else:
        db.execute(sql)
        db.execute("CREATE TABLE paytwin.schema_history(version int PRIMARY KEY, digest text, demo_database text)")
        db.execute("REVOKE ALL ON paytwin.schema_history FROM PUBLIC, anon, authenticated, paytwin_app")
        db.execute("INSERT INTO paytwin.schema_history VALUES (1,%s,NULL)", (digest,))
    for path in sorted((ROOT / "migrations").glob("*.sql")):
        version = int(path.name.split("_")[0])
        if version == 1:
            continue
        sql = path.read_text(encoding="utf8")
        digest = hashlib.sha256(sql.encode()).hexdigest()
        recorded = db.execute("SELECT digest FROM paytwin.schema_history WHERE version=%s", (version,)).fetchone()
        if recorded is not None:
            if recorded != (digest,):
                raise ValueError("Migration checksum mismatch")
            continue
        db.execute(sql)
        db.execute("INSERT INTO paytwin.schema_history(version,digest) VALUES (%s,%s)", (version,digest))


def seed(db, exporter, buyer, reset=False):
    db.execute("SET LOCAL search_path=paytwin,pg_catalog")
    db.execute("SELECT pg_advisory_xact_lock(732001)")
    db.execute("LOCK TABLE organizations, memberships, relationships IN SHARE ROW EXCLUSIVE MODE")
    if not exporter or not buyer or exporter.lower() == buyer.lower():
        raise ValueError("Two distinct existing demo account emails required")
    actors = []
    for email in (exporter, buyer):
        rows = db.execute("SELECT id FROM auth.users WHERE lower(email)=lower(%s) AND deleted_at IS NULL", (email,)).fetchall()
        if len(rows) != 1:
            raise ValueError("Expected exactly one live Auth user per demo email")
        actors.append(rows[0][0])
    rel, version = demo_id(1), demo_id(11)
    orgs = [demo_id(4), demo_id(5)]
    marked = db.execute("SELECT demo_database=current_database() FROM schema_history WHERE version=1 FOR UPDATE").fetchone()[0]
    if marked is None:
        if reset or db.execute("SELECT EXISTS(SELECT FROM organizations)").fetchone()[0]:
            raise ValueError("Initial demo seed requires empty business tables")
        db.execute("UPDATE schema_history SET demo_database=current_database() WHERE version=1")
    else:
        if not marked or set(db.execute("SELECT user_id,organization_id FROM memberships").fetchall()) != set(zip(actors, orgs)):
            raise ValueError("Demo identity mismatch")
        if set(db.execute("SELECT id,demo FROM organizations").fetchall()) != {(org, True) for org in orgs}:
            raise ValueError("Unexpected organizations")
        if db.execute("SELECT id FROM relationships FOR UPDATE").fetchall() != [(rel,)]:
            raise ValueError("Unexpected relationships")
        if not reset:
            return
        # No CASCADE. Any outside references must abort the reset.
        db.execute("""TRUNCATE profiles,invitation_receipts,organizations,memberships,relationships,instruction_versions,
            change_requests,decisions,extraction_runs,transactions,attestations,
            notifications,notification_outbox,audit_events,idempotency_records""")
    insert_sample_pair(db, actors, demo_id)


def insert_sample_pair(db, actors, make_id):
    """Insert one independent pair inside the caller's transaction."""
    rel, version = make_id(1), make_id(11)
    orgs = [make_id(4), make_id(5)]
    for org, actor, role in zip(orgs, actors, ("EXPORTER", "BUYER")):
        db.execute("INSERT INTO organizations VALUES (%s,%s,%s,true)", (org, "Fictional " + role, role))
        db.execute("INSERT INTO memberships(user_id,organization_id) VALUES (%s,%s)", (actor, org))
    db.execute("INSERT INTO relationships(id,exporter_org_id,buyer_org_id,agreed_version_id) VALUES (%s,%s,%s,%s)", (rel,*orgs,version))
    details = dict(schema_version="1", beneficiary_name="Fictional Exporter", bank_name="Sample Bank A",
                   bank_country="BD", account_number="0000123456", iban=None, swift_bic="DEMOBDD1",
                   branch="Sample Branch", routing_code="000123", currency="USD")
    from app.instructions import CompleteDetails, fingerprint
    reviewed = CompleteDetails(**details)
    digest = fingerprint(reviewed)
    db.execute("""INSERT INTO instruction_versions
        (id,relationship_id,version_no,canonical_details,fingerprint,created_by,reviewed_details)
        VALUES (%s,%s,1,%s,%s,%s,%s)""", (version,rel,Jsonb(reviewed.canonical()),digest,actors[0],Jsonb(reviewed.model_dump())))
    for actor, org, action in zip(actors,orgs,("INITIAL_AUTHORIZATION","INITIAL_ACCEPTANCE")):
        db.execute("INSERT INTO audit_events(relationship_id,actor_id,organization_id,action,entity_ref) VALUES (%s,%s,%s,%s,%s)", (rel,actor,org,action,version))
    for n, state in enumerate(("UNPAID","PAID_REPORTED"),30):
        tx = make_id(n)
        db.execute("INSERT INTO transactions VALUES (%s,%s,%s,1250.00,'USD',%s,1,%s)", (tx,rel,f"SAMPLE-INV-{n-29:03}",version,state))
        for actor, org in zip(actors,orgs):
            db.execute("""INSERT INTO attestations(relationship_id,transaction_id,transaction_revision,
                instruction_version_id,instruction_fingerprint,agreement_epoch,actor_id,organization_id)
                VALUES (%s,%s,1,%s,%s,1,%s,%s)""", (rel,tx,version,digest,actor,org))
    for n, body in enumerate(("Please use Sample Bank B, account 0000123456.",
                              "Correction pending. Please confirm the branch.",
                              "Our current instruction remains Sample Bank A, account 0000123456."),40):
        db.execute("INSERT INTO extraction_runs(id,relationship_id,created_by,raw_email,status) VALUES (%s,%s,%s,%s,'PENDING')", (make_id(n),rel,actors[1],body))
    return rel


def main():
    load_dotenv(ROOT / ".env", interpolate=False)
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["migrate","seed","reset"])
    parser.add_argument("--confirm-reset",action="store_true")
    args = parser.parse_args()
    url = os.getenv("DATABASE_URL")
    if not url:
        parser.error("Set DATABASE_URL in backend/.env")
    reset = args.command == "reset"
    if args.command != "migrate" and (os.getenv("APP_ENV") != "demo" or os.getenv("DEMO_ENVIRONMENT") != "true"):
        parser.error("Dedicated demo requires APP_ENV=demo and DEMO_ENVIRONMENT=true")
    if reset and not args.confirm_reset:
        parser.error("Reset requires --confirm-reset")
    with psycopg.connect(url,connect_timeout=8) as db:
        if args.command == "migrate":
            migrate(db)
        else:
            seed(db,os.getenv("DEMO_EXPORTER_EMAIL"),os.getenv("DEMO_BUYER_EMAIL"),reset)
    print(args.command, "complete")


if __name__ == "__main__":
    main()
