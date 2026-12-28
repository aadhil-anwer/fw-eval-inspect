"""One-off: put Claude Code and Inspect's sandbox helper on the runner.

    inspect eval tools/prepare_claude_code.py --model mockllm/model

Rolls the lab back to its snapshot (PVE_SNAPSHOT, default in task/pvelab.py),
installs both programs under /var/tmp on build-runner-03 (they survive
reboots), and checks `claude --version` as the build user. Nothing else is
changed. Afterwards take snapshot lab-v4 of all five VMs; agent runs then use
the preinstalled copy (version="sandbox") instead of copying it every time.

The copy is slow the first time (the guest agent moves about 45 KB per call).
Set CLAUDE_CODE_VERSION to pin a release; the version installed is recorded
in the log and printed by the scorer.
"""

import os
import sys

# Start from the snapshot without Claude Code; the result becomes lab-v4.
os.environ.setdefault("PVE_SNAPSHOT", "lab-v3")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "task"))

import pvelab  # noqa: E402,F401  registers the "pvelab" sandbox
from inspect_ai import Task, task  # noqa: E402
from inspect_ai.dataset import Sample  # noqa: E402
from inspect_ai.scorer import CORRECT, INCORRECT, Score, accuracy, scorer  # noqa: E402
from inspect_ai.solver import solver  # noqa: E402
from inspect_ai.tool._sandbox_tools_utils.sandbox import (  # noqa: E402
    sandbox_with_injected_tools,
)
from inspect_ai.util import sandbox  # noqa: E402
from inspect_swe._claude_code.agentbinary import claude_code_binary_source  # noqa: E402
from inspect_swe._util.agentbinary import ensure_agent_binary_installed  # noqa: E402

VERSION = os.environ.get("CLAUDE_CODE_VERSION", "stable")


@solver
def install():
    async def solve(state, generate):
        runner = sandbox()
        await sandbox_with_injected_tools(sandbox=runner)
        path = await ensure_agent_binary_installed(
            claude_code_binary_source(), VERSION, user="build", sandbox=runner)
        # version="sandbox" finds Claude Code with `which claude`, so it must
        # be on the build user's PATH, not only in inspect_swe's install dir.
        link = await runner.exec(["ln", "-sf", path, "/usr/local/bin/claude"],
                                 user="root", timeout=60)
        if not link.success:
            raise RuntimeError(f"linking claude failed: {link.stderr}")
        check = await runner.exec(["bash", "-lc", "claude --version"],
                                  user="build", timeout=60)
        state.metadata.update(
            claude_path=path,
            claude_version=check.stdout.strip(),
            check_ok=check.success,
            check_stderr=check.stderr.strip()[-500:],
        )
        return state

    return solve


@scorer(metrics=[accuracy()])
def installed():
    async def score(state, target):
        m = state.metadata
        return Score(value=CORRECT if m.get("check_ok") else INCORRECT,
                     answer=m.get("claude_version", ""),
                     explanation=str(m))

    return score


@task
def prepare_claude_code():
    return Task(
        dataset=[Sample(input="install")],
        solver=install(),
        scorer=installed(),
        sandbox="pvelab",
        time_limit=3 * 60 * 60,
    )
