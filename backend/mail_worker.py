"""Run independently of FastAPI. Brevo requests happen outside database transactions."""
import argparse
import httpx
import logging
import time
from urllib.parse import urlsplit
from uuid import uuid4

import psycopg
from psycopg.rows import dict_row
from pydantic import SecretStr

from app.auth import Settings

MAX_ATTEMPTS = 5


class MailSettings(Settings):
    email_provider: str = "brevo"
    brevo_api_key: SecretStr = SecretStr("")
    email_from: str = ""
    workspace_origin: str = ""


def message(config,job):
    origin=config.workspace_origin.rstrip("/")
    parsed=urlsplit(origin)
    if not (parsed.hostname and not parsed.username and not parsed.password and
            not parsed.query and not parsed.fragment and not parsed.path and
            (parsed.scheme=="https" or (parsed.scheme=="http" and parsed.hostname in ("localhost","127.0.0.1")))):
        raise ValueError("Invalid workspace origin")
    title=job["template"].replace("_"," ").capitalize()
    return {
        "sender": {"email": config.email_from, "name": "PAYTWIN"},
        "to": [{"email": job["address"]}],
        "subject": f"PAYTWIN | {title} | {str(job['entity_ref'])[:8]}",
        "textContent": (
            f"PAYTWIN notification — {title}\nReference: {job['entity_ref']}\n\n"
            f"Sign in to review the latest status: {origin}/\n"
            "Decisions can only be made inside PAYTWIN. This email does not confirm payment."
        ),
    }


def validate_mail(config):
    key = config.brevo_api_key.get_secret_value().strip()
    if config.email_provider != "brevo" or not key or not key.isascii() or not key.isprintable():
        raise ValueError("Set EMAIL_PROVIDER=brevo and BREVO_API_KEY")
    if "@" not in config.email_from:
        raise ValueError("Set EMAIL_FROM to a verified Brevo sender")


def deliver(config,job):
    validate_mail(config)
    response = httpx.post(
        "https://api.brevo.com/v3/smtp/email",
        headers={"api-key": config.brevo_api_key.get_secret_value().strip()},
        json=message(config,job),
        timeout=10,
        follow_redirects=False,
    )
    response.raise_for_status()
    data = response.json()
    ref = data.get("messageId") if isinstance(data, dict) else None
    if response.status_code != 201 or not isinstance(ref, str) or not ref.strip():
        raise ValueError("Missing Brevo acceptance confirmation")
    return ref


def claim(db):
    with db.transaction():
        row=db.execute("""SELECT o.id,e.entity_ref,o.template,o.attempts
            FROM notification_outbox o JOIN audit_events e USING(event_id)
            WHERE o.delivery_status='queued' AND o.next_attempt_at<=clock_timestamp()
            ORDER BY o.next_attempt_at,o.id LIMIT 1 FOR UPDATE OF o SKIP LOCKED""").fetchone()
        if not row:
            return None
        row["lease"]=uuid4()
        db.execute("""UPDATE notification_outbox SET lease_id=%s,
            next_attempt_at=clock_timestamp()+interval '3 minutes',attempts=attempts+1
            WHERE id=%s""",(row["lease"],row["id"]))
        row["address"]=db.execute("SELECT paytwin.delivery_address(%s,%s) AS email",
                                  (row["id"],row["lease"])).fetchone()["email"]
        return row


def process(db,config,send=deliver):
    job=claim(db)
    if not job:
        return False
    ref=error=None
    status="failed"
    if job["attempts"]>=MAX_ATTEMPTS:
        error="LEASE_EXHAUSTED"
    elif not job["address"]:
        error="RECIPIENT_UNAVAILABLE"
    else:
        try:
            ref=send(config,job)
            status="provider_accepted"
        except (OSError,ValueError,httpx.HTTPError) as exc:
            error=type(exc).__name__
            if job["attempts"]+1<MAX_ATTEMPTS:
                status="queued"
    with db.transaction():
        db.execute("""UPDATE notification_outbox SET delivery_status=%s,provider_ref=%s,
            last_error=%s,lease_id=NULL,accepted_at=CASE WHEN %s::text='provider_accepted'
            THEN clock_timestamp() END,next_attempt_at=clock_timestamp()+%s*interval '1 second'
            WHERE id=%s AND lease_id=%s""",
            (status,ref,error,status,30*2**min(job["attempts"],4),job["id"],job["lease"]))
    logging.info("Mail job %s status=%s error=%s",job["id"],status,error)
    return True


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--once",action="store_true",help="Process at most one due job")
    args=parser.parse_args()
    config=MailSettings()
    validate_mail(config)
    logging.basicConfig(level=logging.INFO)
    while True:
        try:
            with psycopg.connect(config.app_database_url.get_secret_value(),autocommit=True,
                                  sslmode="require",connect_timeout=5,row_factory=dict_row) as db:
                db.execute("SET ROLE paytwin_app")
                db.execute("SET search_path=pg_catalog,paytwin")
                while True:
                    worked=process(db,config)
                    if args.once:
                        return
                    if not worked:
                        time.sleep(4)
        except psycopg.Error:
            logging.error("Database unavailable")
            if args.once:
                raise SystemExit(1)
            time.sleep(10)


if __name__=="__main__":
    main()
