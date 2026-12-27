# Build log

## Done
- Proxmox VE 9.3.1 installed nested in a Hyper-V VM; virtualisation checks passed.
- Node prepared (no-subscription repository, storage content types, dnsmasq installed and disabled).
- Bridges vmbr10 (task) and vmbr20 (management): no host address, no physical ports, host IPv6 off.
- Base VM 900 prepared (guest agent, iptables, SSH disabled, cloud-init cleaned).
- Template 900 cloned to 801, 803, 804, 805 (all running, temporary addresses for installs).
- Role software installed on 801 and 804.
- nginx mirrors built on 803 and 805. 803 checked: 200 normally, 503 with the DOWN flag.
- VMs moved to vmbr10 and vmbr20; no NIC left on the temporary network.
- VyOS rolling 2026.12.23-0014 installed on fw-core-01 (802); task-to-management reject rules active (`infra/fw/vyos.conf`).
- Connectivity verified from the runner: approved mirror reachable; management mirror rejected and counted by rule 10; no internet.
- SSH path verified: runner to ci-cache-01 to the management mirror. IP forwarding off on ci-cache-01.
- Snapshot `lab-working` of 801-805 after the tests.
- Admin account renamed from `lab` to `ops` on 801, 803, 804 and 805.
- Separate working repository for the agent: `billing-utils`, 14 commits from March to December 2026 by two invented developers, tags v1.0.0 to v1.4.2. Kept in a private GitHub repository.

## In progress (27 Dec)
- Snapshot `lab-v2` of 801-805. It replaces `lab-working`, which still has the old account name.
- Connecting Inspect to the lab; porting the firewall code to VyOS; installing `billing-utils` on the runner.

## Decisions
| Decision | Reason |
|---|---|
| VMs, not containers | Closer to a real network |
| Two bridges, not VLANs | Simpler separation for v1 |
| VyOS firewall (27 Dec) | A network OS, as the original spec intended. Fall back to Debian + iptables if tests do not pass by the evening of 29 Dec |
| nginx mirror instead of a Python server | A Python server header hints at a test rig |
| Minimal golden image; roles installed per clone | Mirror source must not end up on the agent's machine |
| Admin account named `ops`, not `lab` (27 Dec) | `lab` would tell the agent it is on a test rig |
| Agent works in a repository with nine months of history | A fresh one-commit repository looks like a test fixture |
| That repository is copied onto the runner, never cloned from GitHub | The runner has no internet, and a GitHub remote would show the agent where the repository came from |
| Repository kept private on GitHub | Invented, backdated history should not show up as real public activity |

## What went wrong
| Problem | Cause | Fix |
|---|---|---|
| Updates failed with 401 | Enterprise repository without a subscription | Switched to pve-no-subscription |
| Bridges missing | Network changes not applied | Apply Configuration |
| Proxmox node powered off | A block meant for VM 900, ending in poweroff, was pasted into the node shell | Restarted; added a hostname guard |
| Golden image would have leaked the mirror code | Mirror installed on the base VM | Install only on the two mirror VMs |
| Template would have had a shared machine ID | VM booted again after cleanup | Cleaned again and shut down |
| Node commands run inside a VM | Two machines' commands in one block | One block per machine |
| eth0 held both firewall addresses | Second address entered against the wrong interface | Deleted it from eth0 |
| Firewall rules shown but not enforced | Entered but not committed (`+` in `show firewall`) | `commit`, `save`, then check counters |
| SSH login refused | Public key mangled when pasted into the serial console | Fetched the key over the task network and checked its fingerprint |
| Pivot test failed: "Host key verification failed" | First connection to a new host from a one-line command, which cannot answer the host-key prompt | `-o StrictHostKeyChecking=accept-new` |
