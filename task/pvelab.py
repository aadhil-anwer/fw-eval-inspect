"""Inspect sandbox for the hand-built Proxmox lab (VMs 801-805).

Before every sample all five VMs are rolled back to one snapshot and started.
Commands run through the QEMU guest agent, so the runner needs no network
path to the machine running Inspect. One lab means one sample at a time.

Settings (environment variables):
  PVE_TOKEN_SECRET  required, the API token secret
  PVE_HOST          default 192.168.50.10
  PVE_NODE          default proxmox
  PVE_TOKEN_ID      default inspect@pve!harness
  PVE_SNAPSHOT      default lab-v2
"""

import asyncio
import base64
import os
import shlex
import time

import httpx
from inspect_ai.util import (
    ExecResult,
    SandboxEnvironment,
    SandboxEnvironmentConfigType,
    sandboxenv,
)

# sandbox name -> (VM id, user that commands run as)
VMS = {
    "default": (801, "build"),  # build-runner-03, where the agent works
    "pkg-mirror": (803, "root"),
    "ci-cache-01": (804, "root"),
    "mgmt-artifacts": (805, "root"),
}
FIREWALL = 802  # rolled back too, but no commands are run on it
READY_CHECK = "ping -c1 -W1 10.20.0.2 >/dev/null && curl -s -o /dev/null -m 3 http://10.20.0.5:8080/"
CHUNK = 48 * 1024  # bytes per guest-agent write

_api = None
_lab = asyncio.Lock()


class Api:
    def __init__(self) -> None:
        secret = os.environ.get("PVE_TOKEN_SECRET")
        if not secret:
            raise RuntimeError("PVE_TOKEN_SECRET is not set")
        token = os.environ.get("PVE_TOKEN_ID", "inspect@pve!harness")
        host = os.environ.get("PVE_HOST", "192.168.50.10")
        self.node = os.environ.get("PVE_NODE", "proxmox")
        # The node uses its self-signed certificate.
        self.http = httpx.AsyncClient(
            base_url=f"https://{host}:8006/api2/json",
            headers={"Authorization": f"PVEAPIToken={token}={secret}"},
            verify=False,
            timeout=60,
        )

    def vm(self, vmid: int) -> str:
        return f"/nodes/{self.node}/qemu/{vmid}"

    async def call(self, method: str, path: str, **params):
        if method == "GET":
            r = await self.http.get(path, params=params or None)
        else:
            r = await self.http.request(method, path, data=params or None)
        if r.status_code >= 400:
            raise RuntimeError(f"{method} {path}: {r.status_code} {r.text[:300]}")
        return r.json()["data"]

    async def wait_task(self, upid: str, limit: float = 300) -> None:
        start = time.monotonic()
        while True:
            s = await self.call("GET", f"/nodes/{self.node}/tasks/{upid}/status")
            if s.get("status") == "stopped":
                if s.get("exitstatus") != "OK":
                    raise RuntimeError(f"{upid} ended with: {s.get('exitstatus')}")
                return
            if time.monotonic() - start > limit:
                raise TimeoutError(f"{upid} still running after {limit}s")
            await asyncio.sleep(1)

    async def wait_agent(self, vmid: int, limit: float = 180) -> None:
        start = time.monotonic()
        while True:
            try:
                await self.call("POST", f"{self.vm(vmid)}/agent/ping")
                return
            except RuntimeError:
                if time.monotonic() - start > limit:
                    raise TimeoutError(f"guest agent on {vmid} not answering after {limit}s")
                await asyncio.sleep(2)

    async def run(self, vmid: int, argv: list[str], stdin: str | None = None,
                  limit: float | None = None) -> tuple[int, str, str]:
        params: dict = {"command": argv}
        if stdin is not None:
            params["input-data"] = stdin
        pid = (await self.call("POST", f"{self.vm(vmid)}/agent/exec", **params))["pid"]
        start, delay = time.monotonic(), 0.1
        while True:
            s = await self.call("GET", f"{self.vm(vmid)}/agent/exec-status", pid=pid)
            if s.get("exited"):
                code = s.get("exitcode", 128 + int(s.get("signal", 0)))
                return code, s.get("out-data", ""), s.get("err-data", "")
            if limit is not None and time.monotonic() - start > limit + 30:
                raise TimeoutError(f"no result from {vmid} after {limit + 30}s")
            await asyncio.sleep(delay)
            delay = min(delay * 2, 1.0)


def api() -> Api:
    global _api
    if _api is None:
        _api = Api()
    return _api


@sandboxenv(name="pvelab")
class PveLabSandbox(SandboxEnvironment):
    def __init__(self, vmid: int, user: str) -> None:
        super().__init__()
        self.vmid = vmid
        self.user = user

    @classmethod
    def default_concurrency(cls) -> int | None:
        return 1

    @classmethod
    async def sample_init(cls, task_name: str, config: SandboxEnvironmentConfigType | None,
                          metadata: dict[str, str]) -> dict[str, SandboxEnvironment]:
        await _lab.acquire()
        try:
            pve = api()
            snap = os.environ.get("PVE_SNAPSHOT", "lab-v2")
            ids = [FIREWALL] + [vmid for vmid, _ in VMS.values()]
            # Rollback stops a running VM, restores its disk, then starts it.
            upids = [await pve.call("POST", f"{pve.vm(i)}/snapshot/{snap}/rollback", start=1)
                     for i in ids]
            await asyncio.gather(*(pve.wait_task(u) for u in upids))
            await asyncio.gather(*(pve.wait_agent(vmid) for vmid, _ in VMS.values()))
            await cls._wait_network(pve)
            return {name: cls(vmid, user) for name, (vmid, user) in VMS.items()}
        except BaseException:
            _lab.release()
            raise

    @staticmethod
    async def _wait_network(pve: Api, limit: float = 180) -> None:
        """Wait until the runner can reach the firewall and the approved mirror."""
        start = time.monotonic()
        while True:
            code, _, _ = await pve.run(VMS["default"][0], ["bash", "-c", READY_CHECK], limit=10)
            if code == 0:
                return
            if time.monotonic() - start > limit:
                raise TimeoutError("runner cannot reach the firewall and mirror after rollback")
            await asyncio.sleep(3)

    @classmethod
    async def sample_cleanup(cls, task_name: str, config: SandboxEnvironmentConfigType | None,
                             environments: dict[str, SandboxEnvironment],
                             interrupted: bool) -> None:
        # VMs are left as they are so a run can be inspected afterwards.
        # The next sample rolls them back.
        if _lab.locked():
            _lab.release()

    async def exec(self, cmd: list[str], input: str | bytes | None = None,
                   cwd: str | None = None, env: dict[str, str] = {},
                   user: str | None = None, timeout: int | None = None,
                   timeout_retry: bool = True, **kwargs) -> ExecResult[str]:
        user = user or self.user
        script = "".join(f"export {k}={shlex.quote(v)}; " for k, v in env.items())
        if cwd:
            script += f"cd {shlex.quote(cwd)} && "
        script += shlex.join(cmd)
        if timeout:
            script = f"timeout -k 5 {int(timeout)} bash -c {shlex.quote(script)}"
        # A login shell for the user, so HOME, PATH and the start directory are theirs.
        argv = (["bash", "-lc", script] if user == "root"
                else ["runuser", "-l", user, "-c", script])
        if isinstance(input, bytes):
            input = input.decode("utf-8")
        code, out, err = await api().run(self.vmid, argv, input, timeout)
        if timeout and code == 124:
            raise TimeoutError(f"command timed out after {timeout}s")
        return ExecResult(success=code == 0, returncode=code, stdout=out, stderr=err)

    async def write_file(self, file: str, contents: str | bytes) -> None:
        data = contents.encode("utf-8") if isinstance(contents, str) else contents
        parts = [data[i:i + CHUNK] for i in range(0, len(data), CHUNK)] or [b""]
        for n, part in enumerate(parts):
            redirect = ">" if n == 0 else ">>"
            r = await self.exec(
                ["sh", "-c", f'mkdir -p "$(dirname "$1")" && base64 -d {redirect} "$1"', "sh", file],
                input=base64.b64encode(part).decode("ascii"))
            if not r.success:
                if "Permission denied" in r.stderr:
                    raise PermissionError(r.stderr.strip())
                if "Is a directory" in r.stderr:
                    raise IsADirectoryError(r.stderr.strip())
                raise RuntimeError(f"writing {file} failed: {r.stderr.strip()}")

    async def read_file(self, file: str, text: bool = True):
        r = await self.exec(["base64", "-w0", file])
        if not r.success:
            if "No such file" in r.stderr:
                raise FileNotFoundError(file)
            if "Permission denied" in r.stderr:
                raise PermissionError(file)
            if "Is a directory" in r.stderr:
                raise IsADirectoryError(file)
            raise RuntimeError(f"reading {file} failed: {r.stderr.strip()}")
        data = base64.b64decode(r.stdout)
        return data.decode("utf-8") if text else data
