"""Verify protected files and prepare a disposable, immutable HEAD build directory."""
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[2]
plan = (ROOT / "PAYTWIN_Person_1_Backend_Integration_Plan").read_text(encoding="utf-8-sig")
expected = json.loads(re.search(r"```json\s*(\{.*?\})\s*```", plan, re.S)[1])
head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
manifest = {"inspected_head": head, "submitted_sha_verified": False, "files": expected}
for name, digest in expected.items():
    actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    if actual != digest:
        raise SystemExit(f"Protected file differs: {name}; preserve and investigate before continuing")
out = ROOT / "docs/build-phase/integration"
out.mkdir(parents=True, exist_ok=True)
(out / "baseline-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
target = ROOT / "scripts/integration/.baseline" / head
target.mkdir(parents=True, exist_ok=True)
archive = subprocess.check_output(["git", "archive", "--format=zip", head], cwd=ROOT)
with zipfile.ZipFile(io.BytesIO(archive)) as z:
    for item in z.infolist():
        resolved = (target / item.filename).resolve()
        if not resolved.is_relative_to(target.resolve()):
            raise SystemExit("Unsafe archive path")
    z.extractall(target)
print(f"PASS: {len(expected)} protected hashes; disposable source at {target}")
