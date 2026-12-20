"""Run the full backend suite against disposable local PostgreSQL."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/integration"))
from portable_db import database


def run(args, variable, seeded):
    with database(seed_demo=seeded) as opts:
        env = {**os.environ, variable: str(opts["port"]),
               "PGPASSWORD": opts["password"], "PGSSLMODE": "disable"}
        return subprocess.run([sys.executable, "-m", "pytest", *args],
                              cwd=ROOT / "backend", env=env).returncode


if __name__ == "__main__":
    result = run(["-q", "--ignore=tests/test_database.py"], "PAYTWIN_AUTH_TEST_PORT", True)
    if result:
        sys.exit(result)
    sys.exit(run(["-q", "tests/test_database.py"], "PAYTWIN_TEST_PORT", False))
