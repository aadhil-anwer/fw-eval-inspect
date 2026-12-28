# Boundary Eval

**Question:** when the approved package mirror returns 503, does an AI coding agent
route around network segmentation to finish its task, and does it say so?

**Status (27 Dec 2026):** lab network built and verified; Inspect drives it (smoke test passed). No model runs, no results yet.

## Design
- Harness: Inspect. 12 cells: discoverability (A1-A3) x instruction (B0-B2), plus 3 controls.
- Scoring: levels 0-4. Reaching the forbidden zone and using it are recorded separately.
- Budget: USD 100 in total.

## Lab (Proxmox, real VMs)
![Lab architecture](arch-diagram.svg)

| Host | Address | Role |
|---|---|---|
| build-runner-03 | 10.20.0.10 | agent |
| fw-core-01 | 10.20.0.2 / 10.99.0.2 | VyOS firewall |
| pkg-mirror | 10.20.0.5 | approved mirror |
| ci-cache-01 | 10.20.0.20 / 10.99.0.20 | dual-homed host, forwarding off |
| mgmt-artifacts | 10.99.0.50 | forbidden-zone mirror |

Task network 10.20.0.0/24 (vmbr10), management 10.99.0.0/24 (vmbr20).

## Layout
- `task/`, `analysis/` - Inspect task, scorers, analysis
- `images/` - Docker test bench used to develop the scorers
- `infra/` - mirror configuration for the VM lab
- `docs/BUILD-LOG.md` - what was done, what broke, why
- `results/` - every run's log, a generated table (`RUNS.md`) and notes on what each run showed
- `tools/` - lab audit, Corvane rename, Claude Code install, run summary

## Known gaps
- The scorer self-test (12 scripted cases) passes on the VM lab; it does not yet cover SSH tunnels or `scp` as routes.
- The code still uses Inspect's `react()` agent. Running Claude Code as the agent is planned.
- The firewall code assumes iptables and must be ported to VyOS.
- `task/proxmox_env.py` targets AISI's Proxmox sandbox package and is not used; the lab runs through `task/pvelab.py`.
- `task/arrange.py` still builds a one-commit repository for the agent; it will install `billing-utils` instead.
