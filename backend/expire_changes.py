"""Run a bounded batch once or poll every minute during local development."""
import argparse
import time
from app.auth import settings
from app.changes import expire
import psycopg
from psycopg.rows import dict_row


def sweep(db):
    rows = db.execute("""SELECT r.id,r.pending_change_id FROM relationships r
        JOIN change_requests c ON c.id=r.pending_change_id
        WHERE c.expires_at<=clock_timestamp()
        AND c.status IN ('AWAITING_EXPORTER_AUTHORIZATION','AWAITING_BUYER_ACCEPTANCE')
        ORDER BY c.expires_at LIMIT 100 FOR UPDATE OF r SKIP LOCKED""").fetchall()
    return sum(expire(db,row) for row in rows)


def once():
    with psycopg.connect(settings.app_database_url.get_secret_value(),sslmode="require",
                         connect_timeout=5,row_factory=dict_row) as db:
        db.execute("SET LOCAL ROLE paytwin_app")
        db.execute("SET LOCAL search_path=pg_catalog,paytwin")
        count=sweep(db)
    return count


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--watch",action="store_true")
    watch=parser.parse_args().watch
    while True:
        try:
            count=once()
            if count or not watch:
                print("Expired requests",count,flush=True)
        except psycopg.Error as error:
            if not watch:
                raise
            print("Expiry check failed, retrying in one minute",type(error).__name__,flush=True)
        if not watch:
            break
        time.sleep(60)
