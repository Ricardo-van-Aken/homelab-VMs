# Network isolation

A service that is reached from the internet, or that runs code we do not
trust, gets a VM on a network of its own, with an egress VM as its only
way in and out.

```mermaid
flowchart LR
  lan([LAN, vmbr0]) --- egress[egress VM<br>10.0.1.N and 10.250.N.1]
  egress --- net[isolated bridge vmbrN<br>10.250.N.0/24]
  net --- vm[isolated VM]
  egress -->|tunnel| out([internet])
```

## Numbering

`N` is the last octet of the egress VM's LAN address. It names the bridge
`vmbrN` and the network `10.250.N.0/24`, where the egress VM is `.1`.

A service has ten numbers, from a multiple of ten. Its isolated VM and its
egress VM take two of them, the isolated VM first.

| Service | Isolated VM | Egress VM |
|---|---|---|
| git, with forgejo-git on the LAN at `.110` | git-mirror `10.250.112.111` | git-mirror-egress `10.0.1.112` |
| torrent | torrent `10.250.151.150` | torrent-egress `10.0.1.151` |
| minecraft | minecraft-server1 `10.250.171.170` | minecraft-server1-egress `10.0.1.171` |

## The two VMs

* Both are VMs, never containers, and both have `pve_vm.untrusted: true`:
  fixed memory, no guest agent, no shares, no passed-through devices.
* The isolated VM has `lan: none`, public `nameservers`, `wait_for_ssh:
  false`, and `isolated_egress` naming its egress VM. Ansible reaches it
  with a `ProxyJump` through that VM.
* Data goes on a disk of its own (`pve_vm.disks`), never on a share.
* The egress VM runs role `egress`. Its bridge goes in
  `pve_network_isolated_bridges`.

## What passes

| Traffic | Set in |
|---|---|
| in, from the tunnel's side | `egress_inbound` |
| in, from one machine on the LAN | `egress_lan_inbound` |
| metrics and logs, for the monitoring VM | `monitoring: true` on the VM, `egress_monitoring_ports` on its egress VM |

* The router never forwards a port to a service; only the VPN's.
* Every port opened in the inventory carries a comment on its line saying
  why: `port: 443  # the web UI`.

## Plays

Role `run_groups` puts machines in two groups at the start of every run.
`playbooks/site.yml` uses them in its `hosts:` lines.

| Group | Holds | Effect |
|---|---|---|
| `isolated` | every machine with `isolated_egress` | left out of the shared base play; set up after the egress VMs |
| `tunnel_down` | an isolated machine whose egress VM has no tunnel up | left out of every play that installs something |

A service's play names its own group, minus `stopped` and `tunnel_down`:
`hosts: mirror:!stopped:!tunnel_down`.
