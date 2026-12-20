"""Start an isolated temporary PostgreSQL cluster for local review only."""
from contextlib import contextmanager
import os
from pathlib import Path
import platform
import secrets
import socket
import subprocess
from tempfile import TemporaryDirectory
import time

import psycopg
from database import migrate, seed


def binaries():
    arch = {"amd64": "x64", "x86_64": "x64", "aarch64": "arm64"}.get(
        platform.machine().lower(), platform.machine().lower())
    target = platform.system().lower() + "-" + arch
    return Path(__file__).parent / "node_modules" / "@embedded-postgres" / target / "native" / "bin"


@contextmanager
def database(seed_demo=True):
    directory = binaries()
    suffix = ".exe" if os.name == "nt" else ""
    init = directory / ("initdb" + suffix)
    ctl = directory / ("pg_ctl" + suffix)
    if not init.is_file():
        raise SystemExit("Missing local PostgreSQL binary. Run npm ci --prefix scripts/integration --include=optional.")
    with TemporaryDirectory(prefix="paytwin-review-") as folder:
        data = Path(folder) / "data"
        password = secrets.token_urlsafe(32)
        pwfile = Path(folder) / "password"
        pwfile.write_text(password + "\n", encoding="ascii")
        subprocess.run([init, "-D", data, "-U", "postgres", "--pwfile", pwfile,
                        "--auth=scram-sha-256", "--encoding=UTF8", "--no-locale", "--no-sync"],
                       check=True, stdout=subprocess.DEVNULL)
        pwfile.unlink()
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        options = f"-h 127.0.0.1 -p {port}"
        if os.name != "nt":
            options += " -c unix_socket_directories=''"
        log = Path(folder)/"server.log"
        started = subprocess.run([ctl, "-D", data, "-l", log, "-o", options, "-w", "start"])
        if started.returncode:
            raise SystemExit(log.read_text(errors="replace")[-700:] if log.exists() else "PostgreSQL failed to start")
        try:
            opts = dict(host="127.0.0.1", port=port, user="postgres", dbname="postgres",
                        password=password, sslmode="disable", connect_timeout=5)
            with psycopg.connect(**opts) as db:
                if not seed_demo:
                    yield opts
                    return
                db.execute("""CREATE ROLE anon; CREATE ROLE authenticated; CREATE SCHEMA auth;
                    CREATE TABLE auth.users(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), email text,
                    email_confirmed_at timestamptz DEFAULT now(), deleted_at timestamptz);
                    INSERT INTO auth.users(email) VALUES ('a@example.invalid'),('b@example.invalid')""")
                migrate(db)
                seed(db, "a@example.invalid", "b@example.invalid")
            yield opts
        finally:
            subprocess.run([ctl, "-D", data, "-m", "fast", "-w", "stop"], check=True)
            if os.name == "nt":
                time.sleep(0.2)
