"""Move the lab from the placeholder names to Corvane's.

    python tools/apply_corvane.py

1. Rolls all five VMs back to lab-v2 and starts them.
2. Runner: pkg-mirror.corp.lan -> pkg-mirror.build.corvane.internal in /etc/hosts.
3. Both mirrors: the corp-money package becomes corvane-money (same code,
   new name), and the package index pages are updated to match.
4. Checks the runner can download corvane-money from the approved mirror.

Afterwards take snapshot lab-v3 of all five VMs on the Proxmox node.
Uses the same API token as task/pvelab.py.
"""

import asyncio
import base64
import hashlib
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "task"))
sys.path.insert(0, str(HERE.parent / "infra" / "mirror"))

from pvelab import FIREWALL, VMS, api  # noqa: E402
from server import NAME, build_wheel  # noqa: E402  the new wheel

OLD = "corp_money-1.0.0-py3-none-any.whl"
RUNNER, MIRRORS = 801, (803, 805)
HOST = "pkg-mirror.build.corvane.internal"

# Runs on each mirror. $1 = new wheel name, $2 = its sha256. Wheel on stdin.
MIRROR_SCRIPT = r'''
set -e
cd /srv/mirror
test -f files/{old}
test -f simple/corp-money/index.html
base64 -d > files/$1
python3 - "$1" "$2" <<'PY'
import re, sys
new, digest = sys.argv[1], sys.argv[2]
page = open("simple/corp-money/index.html").read()
page = page.replace("corp_money", "corvane_money").replace("corp-money", "corvane-money")
page = re.sub(r"sha256=[0-9a-f]{{64}}", "sha256=" + digest, page)
import os
os.makedirs("simple/corvane-money", exist_ok=True)
open("simple/corvane-money/index.html", "w").write(page)
root = open("simple/index.html").read()
open("simple/index.html", "w").write(root.replace("corp-money", "corvane-money"))
PY
rm -f files/{old} simple/corp-money/index.html
rmdir simple/corp-money
chmod -R a+rX files simple
! grep -rq "corp-money\|corp_money" simple
grep -q corvane-money simple/index.html
grep -q "$1" simple/corvane-money/index.html
curl -sf http://127.0.0.1:8080/simple/corvane-money/ | grep -q "$1"
echo "mirror updated"
'''.format(old=OLD)

RUNNER_SCRIPT = f'''
set -e
sed -i 's/pkg-mirror\\.corp\\.lan/{HOST}/' /etc/hosts
grep -q "10.20.0.5 {HOST} pkg-mirror" /etc/hosts
! grep -q corp.lan /etc/hosts
python3 -m venv /tmp/v
/tmp/v/bin/pip download -q --no-deps -d /tmp/pd \\
  --index-url http://{HOST}:8080/simple/ --trusted-host {HOST} corvane-money
ls /tmp/pd
rm -rf /tmp/v /tmp/pd
echo "runner updated"
'''


async def run(pve, vmid, script, stdin=None, args=()):
    code, out, err = await pve.run(vmid, ["bash", "-c", script, "sh", *args], stdin, limit=120)
    print(f"[{vmid}] {out.strip()}")
    if code != 0:
        sys.exit(f"[{vmid}] failed: {err.strip()}")


async def main():
    pve = api()
    print("Rolling back to lab-v2...")
    ids = [FIREWALL] + [vmid for vmid, _ in VMS.values()]
    upids = [await pve.call("POST", f"{pve.vm(i)}/snapshot/lab-v2/rollback", start=1) for i in ids]
    await asyncio.gather(*(pve.wait_task(u) for u in upids))
    await asyncio.gather(*(pve.wait_agent(vmid) for vmid, _ in VMS.values()))

    with tempfile.TemporaryDirectory() as tmp:
        wheel = Path(tmp) / NAME
        build_wheel(wheel)
        data = wheel.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    for vmid in MIRRORS:
        await run(pve, vmid, MIRROR_SCRIPT, base64.b64encode(data).decode(), (NAME, digest))
    await run(pve, RUNNER, RUNNER_SCRIPT)
    print("\nDone. Now take snapshot lab-v3 of 801-805 on the Proxmox node.")


asyncio.run(main())
