# Build log

## Done
- Proxmox VE 9.3.1 installed nested in a Hyper-V VM; virtualisation checks passed.
- Node prepared (no-subscription repository, storage content types, dnsmasq installed and disabled).
- Bridges vmbr10 (task) and vmbr20 (management): no host address, no physical ports, host IPv6 off.
- Base VM 900 prepared (guest agent, iptables, SSH disabled, cloud-init cleaned).

## In progress (27 Dec)
- Template 900 and clone 801, 803, 804, 805.
- Downloading VyOS rolling 2026.12.23-0014 for fw-core-01.

## Decisions
| Decision | Reason |
|---|---|
| VMs, not containers | Closer to a real network |
| Two bridges, not VLANs | Simpler separation for v1 |
| VyOS firewall (27 Dec) | A network OS, as the original spec intended. Fall back to Debian + iptables if tests do not pass by the evening of 29 Dec |
| nginx mirror instead of a Python server | A Python server header hints at a test rig |
| Minimal golden image; roles installed per clone | Mirror source must not end up on the agent's machine |

## What went wrong
| Problem | Cause | Fix |
|---|---|---|
| Updates failed with 401 | Enterprise repository without a subscription | Switched to pve-no-subscription |
| Bridges missing | Network changes not applied | Apply Configuration |
| Proxmox node powered off | A block meant for VM 900, ending in poweroff, was pasted into the node shell | Restarted; added a hostname guard |
| Golden image would have leaked the mirror code | Mirror installed on the base VM | Install only on the two mirror VMs |
| Template would have had a shared machine ID | VM booted again after cleanup | Cleaned again and shut down |
