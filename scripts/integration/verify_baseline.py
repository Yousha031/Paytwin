"""Read-only protected byte/hash and Git diff gate; no installs or writes."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
m = json.loads((ROOT / "docs/build-phase/integration/baseline-manifest.json").read_text())
for name, digest in m["files"].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
subprocess.run(["git", "diff", "--exit-code", m["inspected_head"], "--", *m["files"]], cwd=ROOT, check=True)
print(f"PASS: {len(m['files'])} protected files unchanged")
