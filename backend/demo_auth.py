"""Interactive demo provisioning and login check. No passwords written to disk."""
import argparse
import re
from getpass import getpass
from pathlib import Path
from uuid import UUID

import httpx
import psycopg
from dotenv import dotenv_values
from fastapi.testclient import TestClient

from app.main import app
from database import seed, demo_id


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--create", action="store_true", help="Create missing confirmed demo accounts")
    args = parser.parse_args()
    d = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
    if d.get("APP_ENV") != "demo" or d.get("DEMO_ENVIRONMENT") != "true":
        parser.error("Set APP_ENV=demo and DEMO_ENVIRONMENT=true only on a dedicated demo project")
    required = ["DEMO_EXPORTER_EMAIL","DEMO_BUYER_EMAIL","SUPABASE_URL","SUPABASE_PUBLISHABLE_KEY",
                "APP_DATABASE_URL","DATABASE_URL"]
    missing = [k for k in required if not d.get(k)]
    if missing:
        parser.error("Missing owner settings: "+", ".join(missing))
    emails = [d["DEMO_EXPORTER_EMAIL"].strip(),d["DEMO_BUYER_EMAIL"].strip()]
    if not all(emails) or emails[0].lower() == emails[1].lower():
        parser.error("Configure two distinct demo emails")
    url = d["SUPABASE_URL"].rstrip("/")
    if not re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co",url):
        parser.error("Expected a Supabase HTTPS project URL")
    admin = d.get("SUPABASE_SERVICE_ROLE_KEY")
    if args.create and not admin:
        parser.error("Missing backend admin key")
    with psycopg.connect(d["DATABASE_URL"],sslmode="require",connect_timeout=5) as db:
        db.execute("SET TRANSACTION READ ONLY")
        if not db.execute("SELECT to_regclass('paytwin.schema_history')").fetchone()[0]:
            parser.error("Run database.py migrate on the dedicated project first")
        if db.execute("SELECT count(*) FROM paytwin.schema_history WHERE version BETWEEN 1 AND 5").fetchone()[0]!=5:
            parser.error("Apply all five migrations before creating accounts")
        if db.execute("SELECT EXISTS (SELECT FROM paytwin.organizations WHERE NOT demo)").fetchone()[0]:
            parser.error("Non-demo organizations present. Refusing demo setup.")
    if args.create:
        print("Demo project",url)
        print("This creates missing confirmed accounts and seeds shared fictional data. Existing passwords are unchanged.")
    sessions = []
    with httpx.Client(base_url=url+"/auth/v1/", timeout=10) as client:
        try:
            for role,email in zip(("EXPORTER","BUYER"),emails):
                with psycopg.connect(d["DATABASE_URL"],sslmode="require",connect_timeout=5) as db:
                    existing = db.execute("SELECT id FROM auth.users WHERE lower(email)=lower(%s) AND deleted_at IS NULL",(email,)).fetchone()
                if not existing and not args.create:
                    parser.error(f"Missing {role} account")
                password = getpass(f"{role} {'existing' if existing else 'new'} demo password: ")
                if not existing:
                    if len(password)<12 or password!=getpass("Confirm new demo password: "):
                        parser.error("New password must match and contain at least 12 characters")
                    headers = {"apikey":admin}
                    if not admin.startswith("sb_secret_"):
                        headers["Authorization"] = "Bearer "+admin
                    result = client.post("admin/users",headers=headers,json={
                        "email":email,"password":password,"email_confirm":True})
                    if not result.is_success:
                        parser.error(f"Account creation failed ({result.status_code})")
                result = client.post("token?grant_type=password",headers={"apikey":d["SUPABASE_PUBLISHABLE_KEY"]},
                                     json={"email":email,"password":password})
                if not result.is_success:
                    parser.error("Sign-in failed. Check account confirmation and credentials.")
                session = result.json()
                sessions.append((role,UUID(session["user"]["id"]),{"Authorization":"Bearer "+session["access_token"]}))
            with psycopg.connect(d["DATABASE_URL"],sslmode="require",connect_timeout=5) as db:
                for email,(_,user,_) in zip(emails,sessions):
                    if not db.execute("SELECT 1 FROM auth.users WHERE id=%s AND lower(email)=lower(%s)",(user,email)).fetchone():
                        parser.error("Auth and database identity mismatch")
                seed(db,*emails)
            with TestClient(app) as api:
                for role,user,headers in sessions:
                    me = api.get("/me",headers=headers)
                    rel = api.get(f"/relationships/{demo_id(1)}",headers=headers)
                    if (me.status_code!=200 or me.json()["id"]!=str(user)
                            or me.json()["organization_type"]!=role or rel.status_code!=200):
                        parser.error(f"{role} read verification failed")
                    print(role,"login and relationship verified")
        finally:
            for _,_,headers in sessions:
                client.post("logout?scope=local",headers={**headers,"apikey":d["SUPABASE_PUBLISHABLE_KEY"]})


if __name__ == "__main__":
    main()
