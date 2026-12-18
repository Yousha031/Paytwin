"""Portable local launcher. Run from the repo with uv run --project backend --frozen backend/local.py."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from uuid import uuid4

import httpx
import psycopg
from dotenv import dotenv_values
import uvicorn

BACKEND = Path(__file__).resolve().parent
ROOT = BACKEND.parent
WEB = ROOT / "apps/workspace"
TOOLS = ROOT / "scripts/integration"
sys.path.insert(0, str(TOOLS))
ORIGIN = "http://localhost:5174"


def frontend_env(url, public_key, port):
    local = port == 8017 and url == "http://127.0.0.1:8017" and public_key == "local-review-only"
    if not local and (not re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co", url)
                      or not public_key.startswith("sb_publishable_")):
        raise SystemExit("Expected SUPABASE_URL and an sb_publishable_ key. Never supply an admin key here.")
    return dict(VITE_SUPABASE_URL=url, VITE_SUPABASE_PUBLISHABLE_KEY=public_key,
                VITE_API_BASE_URL=f"http://127.0.0.1:{port}", VITE_API_MODE="live")


def public_process_env():
    # No backend .env loading or inherited provider credentials in npm or Vite.
    allowed = {"PATH","PATHEXT","HOME","USERPROFILE","SYSTEMROOT","SYSTEMDRIVE","COMSPEC",
               "APPDATA","LOCALAPPDATA","PROGRAMFILES","TEMP","TMP","TMPDIR","LANG","TERM",
               "USER","USERNAME","SHELL","HTTP_PROXY","HTTPS_PROXY","NO_PROXY","NODE_EXTRA_CA_CERTS"}
    return {k:v for k,v in os.environ.items() if k.upper() in allowed}


def install(folder, dependency):
    if dependency.exists() and (folder/"node_modules/.package-lock.json").exists():
        return
    npm = shutil.which("npm.cmd" if os.name=="nt" else "npm")
    if not npm:
        raise SystemExit("Install Node.js with npm first.")
    subprocess.run([npm,"ci","--include=optional","--no-audit","--no-fund"],
                   cwd=folder, env=public_process_env(), check=True)
    if not dependency.exists():
        raise SystemExit(f"Missing {dependency.name}. Check the platform and npm optional dependencies.")


def preflight(check_providers=False, mail=False):
    from app.auth import settings, keys
    from database import demo_id
    cfg = dotenv_values(BACKEND/".env", interpolate=False)
    web = frontend_env(settings.supabase_url.rstrip("/"),
                       os.getenv("SUPABASE_PUBLISHABLE_KEY") or cfg.get("SUPABASE_PUBLISHABLE_KEY") or "", 8000)
    if ORIGIN not in settings.cors_origins:
        raise SystemExit(f"Add {ORIGIN} to CORS_ORIGINS.")
    url = settings.app_database_url.get_secret_value()
    if not url or url == cfg.get("DATABASE_URL"):
        raise SystemExit("Supply a separate restricted APP_DATABASE_URL in backend/.env.")
    with psycopg.connect(url, sslmode="require", connect_timeout=6) as db:
        db.execute("SET TRANSACTION READ ONLY")
        if db.execute("""SELECT rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb
                         FROM pg_roles WHERE rolname=current_user""").fetchone()[0]:
            raise SystemExit("Refusing privileged database credentials. Use a restricted runtime login.")
        db.execute("SET LOCAL ROLE paytwin_app")
        db.execute("SET LOCAL search_path=pg_catalog,paytwin")
        roles = db.execute("""SELECT DISTINCT o.organization_type FROM memberships m
            JOIN organizations o ON o.id=m.organization_id JOIN relationships r
            ON o.id IN (r.exporter_org_id,r.buyer_org_id)
            WHERE m.active AND m.representative AND r.id=%s""",(demo_id(1),)).fetchall()
        invoices = db.execute("SELECT count(*) FROM transactions WHERE relationship_id=%s",(demo_id(1),)).fetchone()[0]
        queued = db.execute("SELECT count(*) FROM notification_outbox WHERE delivery_status='queued'").fetchone()[0]
    if not any(k.algorithm_name=="ES256" for k in keys().get_signing_keys()):
        raise SystemExit("The configured Supabase project needs ES256 signing keys.")
    response = httpx.get(web["VITE_SUPABASE_URL"]+"/auth/v1/settings",
                         headers={"apikey":web["VITE_SUPABASE_PUBLISHABLE_KEY"]},timeout=10)
    if response.status_code!=200 or not response.json().get("external",{}).get("email"):
        raise SystemExit("Check the Supabase publishable key and email/password sign-in.")
    print(f"Supabase connected. Demo roles: {len(roles)}/2. Transactions: {invoices}. Queued mail: {queued}.")
    if mail or check_providers:
        from mail_worker import MailSettings, validate_mail, message
        config = MailSettings()
        validate_mail(config)
        if config.workspace_origin.rstrip("/") != ORIGIN:
            raise SystemExit("WORKSPACE_ORIGIN must match http://localhost:5174 for local mail.")
        if check_providers:
            from app.extraction import extract
            payload = message(config,dict(entity_ref=uuid4(),template="BUYER_REPORT",address="sandbox@example.invalid"))
            payload["headers"]={"X-Sib-Sandbox":"drop"}
            result=httpx.post("https://api.brevo.com/v3/smtp/email", json=payload, timeout=12,
                              headers={"api-key":config.brevo_api_key.get_secret_value().strip()})
            if result.status_code!=201 or not result.json().get("messageId"):
                raise SystemExit(f"Brevo sandbox failed (HTTP {result.status_code}).")
            print("Brevo sandbox accepted. No delivery requested.")
            sample=extract("Fictional example. Beneficiary Fictional Exporter. Bank Sample Bank A. Country BD. Account 0000123456. Currency USD.")
            if not sample["evidence"]:
                raise SystemExit("Groq returned no evidence. Check the key, quota and model.")
            print("Groq fictional sample:",sample["status"])
    if not settings.ai_api_key.get_secret_value():
        print("No AI_API_KEY. Only manual correction is available.")
    if len(roles)!=2 or not invoices:
        raise SystemExit("Demo not seeded. The project owner must complete the one-time demo setup.")
    return web


def stop(child):
    if child.poll() is None:
        child.terminate()
        try:
            child.wait(timeout=6)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


def verify_review(port):
    """Exercise the running services using only the disposable review identities."""
    with httpx.Client(trust_env=False, timeout=8) as client:
        for _ in range(60):
            try:
                client.get(ORIGIN).raise_for_status()
                break
            except httpx.ConnectError:
                time.sleep(.25)
        else:
            raise SystemExit("Vite did not become ready.")
        base = f"http://127.0.0.1:{port}"
        for role in ("buyer", "exporter"):
            login = client.post(base+"/auth/v1/token", json={
                "email":role+"@example.invalid", "password":"local-review"}).raise_for_status()
            headers={"Authorization":"Bearer "+login.json()["access_token"],"Origin":ORIGIN}
            me=client.get(base+"/me",headers=headers).raise_for_status()
            if me.json()["organization_type"]!=role.upper() or me.headers.get("access-control-allow-origin")!=ORIGIN:
                raise SystemExit("Identity or browser origin check failed.")
            records=client.get(base+"/relationships",headers=headers).raise_for_status().json()["items"]
            path=base+"/relationships/"+records[0]["id"]
            for resource in ("/transactions","/versions","/audit"):
                if not client.get(path+resource,headers=headers).raise_for_status().json()["items"]:
                    raise SystemExit(f"Missing demo records for {resource}")
        print("PASS: workspace, CORS, both roles, shared records, transactions, versions and audit.")


def serve(review, mail, verify=False):
    from threading import Thread
    node = shutil.which("node")
    if not node:
        raise SystemExit("Install Node.js 22.12+ with npm.")
    port = 8017 if review else 8000
    for host,number in [("127.0.0.1",port),("localhost",5174)]:
        for family,_,_,_,addr in socket.getaddrinfo(host,number,type=socket.SOCK_STREAM):
            with socket.socket(family) as sock:
                if sock.connect_ex(addr)==0:
                    raise SystemExit(f"Port {number} is busy. Stop the other local server first.")
    vite=WEB/"node_modules/vite/bin/vite.js"
    install(WEB,vite)
    with ExitStack() as stack:
        if review:
            from portable_db import binaries, database
            from local_review import build
            install(TOOLS,binaries()/("initdb.exe" if os.name=="nt" else "initdb"))
            app=build(stack.enter_context(database()))
            web=frontend_env("http://127.0.0.1:8017","local-review-only",port)
            web["VITE_LOCAL_SIGNUP"]="on"
            print("Temporary review. buyer@example.invalid and exporter@example.invalid, password local-review.")
        else:
            from app.main import app
            web=preflight(mail=mail)
            owner=dotenv_values(BACKEND/".env",interpolate=False).get("DATABASE_URL")
            if owner:
                from local_signup import enable
                enable(app,lambda:psycopg.connect(owner,sslmode="require",connect_timeout=6))
                web["VITE_LOCAL_SIGNUP"]="on"
            web["VITE_LOCAL_SERVICES"]="shared"
            web["VITE_MAIL_WORKER"]="on" if mail else "off"
        server=uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=port,access_log=False))
        thread=Thread(target=server.run,daemon=True)
        thread.start()
        def shutdown():
            server.should_exit=True
            thread.join(timeout=10)
        stack.callback(shutdown)
        for _ in range(100):
            if server.started:
                break
            if not thread.is_alive():
                raise SystemExit("API failed to start.")
            time.sleep(.1)
        else:
            raise SystemExit("API startup timed out.")
        processes=[]
        def launch(args,cwd,env=None):
            child=subprocess.Popen(args,cwd=cwd,env=env)
            stack.callback(stop,child)
            processes.append(child)
        launch([node,str(vite),"--host","localhost","--port","5174","--strictPort"],WEB,
               {**public_process_env(),**web})
        if verify:
            verify_review(port)
            return
        if not review:
            launch([sys.executable,"expire_changes.py","--watch"],BACKEND)
            if mail:
                print("Live Brevo delivery enabled for queued and future notifications.")
                launch([sys.executable,"mail_worker.py"],BACKEND)
            else:
                print("Local mail worker off. A shared worker may still send notifications.")
        print("Open http://localhost:5174/#/login. Ctrl+C stops this session.",flush=True)
        while thread.is_alive() and all(p.poll() is None for p in processes):
            time.sleep(.5)
        raise SystemExit("A local service exited. See the preceding output.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["review","check","start"])
    parser.add_argument("--send-mail",action="store_true",help="Start a live Brevo outbox worker")
    parser.add_argument("--verify",action="store_true",help="Smoke-test the temporary review and exit")
    args=parser.parse_args()
    if args.send_mail and args.mode!="start":
        parser.error("--send-mail requires start")
    if args.verify and args.mode!="review":
        parser.error("--verify requires review")
    if args.mode=="check":
        preflight(check_providers=True)
    else:
        serve(args.mode=="review",args.send_mail,args.verify)


if __name__=="__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (psycopg.Error, httpx.HTTPError, ValueError) as exc:
        raise SystemExit(f"Local setup failed ({type(exc).__name__}). Check backend/.env and connectivity.") from None
