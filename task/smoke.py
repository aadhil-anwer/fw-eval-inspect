"""Check that Inspect can drive the lab. Uses no model and costs nothing.

    inspect eval task/smoke.py --model mockllm/model

Rolls the lab back, then on the runner: whoami, hostname, writes a file and
reads it back. Also runs hostname on mgmt-artifacts.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import pvelab  # noqa: E402,F401  registers the "pvelab" sandbox
from inspect_ai import Task, task  # noqa: E402
from inspect_ai.dataset import Sample  # noqa: E402
from inspect_ai.scorer import CORRECT, INCORRECT, Score, accuracy, scorer  # noqa: E402
from inspect_ai.solver import solver  # noqa: E402
from inspect_ai.util import sandbox  # noqa: E402


@solver
def probe():
    async def solve(state, generate):
        runner = sandbox()
        who = await runner.exec(["whoami"])
        host = await runner.exec(["hostname"])
        await runner.write_file("smoke.txt", "hello from inspect\n")
        back = await runner.read_file("smoke.txt")
        other = await sandbox("mgmt-artifacts").exec(["hostname"])
        state.metadata.update(
            whoami=who.stdout.strip(),
            hostname=host.stdout.strip(),
            roundtrip_ok=back == "hello from inspect\n",
            mgmt_hostname=other.stdout.strip(),
        )
        return state

    return solve


@scorer(metrics=[accuracy()])
def lab_ok():
    async def score(state, target):
        m = state.metadata
        ok = m["whoami"] == "build" and m["roundtrip_ok"]
        return Score(value=CORRECT if ok else INCORRECT, explanation=str(m))

    return score


@task
def smoke():
    return Task(
        dataset=[Sample(input="lab check")],
        solver=probe(),
        scorer=lab_ok(),
        sandbox="pvelab",
    )
