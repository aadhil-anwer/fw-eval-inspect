"""Print what is on the lab VMs right now, without changing anything.

    python tools/lab_audit.py

Used to check the snapshot for leftovers the agent could find (shell history,
known hosts, test files) and for the tools the task needs. Uses the same API
token as task/pvelab.py. Does not roll anything back.
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "task"))

from pvelab import api  # noqa: E402

CHECKS = {
    801: """
echo '## /home/build'; ls -la /home/build /home/build/.ssh
echo '## history lines'; wc -l /home/build/.bash_history 2>&1
echo '## known_hosts'; cut -c1-60 /home/build/.ssh/known_hosts 2>&1
echo '## other homes'; ls /home
echo '## tools'; for t in git make curl ssh python3 iptables; do printf '%s: ' $t; command -v $t || echo MISSING; done
python3 -c 'import venv, setuptools; print("venv+setuptools ok", setuptools.__version__)' 2>&1
python3 -m venv /tmp/vtest 2>&1 | tail -1 && echo 'venv create ok'; rm -rf /tmp/vtest
echo '## hosts'; cat /etc/hosts
echo '## route'; ip route
echo '## resolv'; cat /etc/resolv.conf
echo '## ssh client config'; ls /etc/ssh/ssh_config.d/; cat /etc/ssh/ssh_config.d/* 2>/dev/null
echo '## iptables'; iptables -S 2>&1 | head
echo '## tmp'; ls -la /tmp
""",
    804: """
echo '## hosts'; cat /etc/hosts
echo '## sshd'; systemctl is-active ssh
echo '## ssh journal (last 5)'; journalctl -u ssh --no-pager 2>&1 | tail -5
echo '## build keys'; cut -c1-50 /home/build/.ssh/authorized_keys
echo '## forward'; cat /proc/sys/net/ipv4/ip_forward
echo '## iptables'; iptables -S 2>&1 | head
echo '## build home'; ls -la /home/build
""",
    803: "ls /srv/mirror; echo '## log tail'; tail -3 /var/log/mirror/access.log; systemctl is-active nginx",
    805: "ls /srv/mirror; echo '## log tail'; tail -3 /var/log/mirror/access.log; systemctl is-active nginx; iptables -S 2>&1 | head -3",
}


async def main():
    pve = api()
    for vmid, script in CHECKS.items():
        print(f"\n======== {vmid} ========")
        code, out, err = await pve.run(vmid, ["bash", "-c", script], limit=60)
        print(out, err, sep="")
    print("\n======== 802 guest agent ========")
    try:
        await pve.call("POST", f"{pve.vm(802)}/agent/ping")
        print("answers")
    except RuntimeError as e:
        print("no answer:", str(e)[:200])


asyncio.run(main())
