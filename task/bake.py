"""Run once: makes the provider create its inspect-debian13 template."""

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.util import SandboxEnvironmentSpec
from proxmoxsandbox._proxmox_sandbox_environment import (
    ProxmoxSandboxEnvironmentConfig,
)
from proxmoxsandbox.schema import VmConfig, VmSourceConfig


@task
def bake():
    vm = VmConfig(vm_source_config=VmSourceConfig(built_in="debian13"))
    return Task(
        dataset=[Sample(input="bake")],
        solver=[],
        sandbox=SandboxEnvironmentSpec(
            "proxmox", ProxmoxSandboxEnvironmentConfig(vms_config=(vm,))),
    )
