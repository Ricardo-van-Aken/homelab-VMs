# Proxmox

[![Proxmox VE 9.2](https://img.shields.io/badge/Proxmox_VE-9.2-E57000?logo=proxmox&logoColor=white)](https://www.proxmox.com)

The host every VM and container runs on. Ansible sets up its storage,
networks and firewall, passes the GPU through, and makes the machines in
the inventory.

## Machines

| Machine | Address | Hardware |
|---|---|---|
| srv1 | 10.0.1.200 | Intel Core Ultra 7 265KF, Asus Prime Z890M-Plus WIFI, 2x16 GB DDR5, AMD Radeon R9 380X, 1 TB NVMe, 2x Seagate IronWolf 8 TB |

## Settings

Under `ansible/inventory/`:

| File | Variable | Set to |
|---|---|---|
| `host_vars/srv1.yml` | `ansible_host` | the host's address |
| `host_vars/srv1.yml` | `pve_storage_pools` | disk ids, from `ls -l /dev/disk/by-id` |
| `host_vars/srv1.yml` | `pve_passthrough_devices` | the GPU's Peripheral Component Interconnect (PCI) functions, from `lspci -D`. Empty skips passthrough |
| `group_vars/all/identity.sops.yaml` | `ssh_keys_authorized` | public keys that may log in to the host and the VMs ([secrets](../secrets.md)) |
| `group_vars/all/main.yml` | `homelab_lan` | your LAN. Only devices on it may SSH in and open the web UI |
| `group_vars/proxmox.yml` | `pve_vms_gateway` | the VMs' default gateway |
| `group_vars/proxmox.yml` | `pve_vms_nameservers` | the VMs' DNS servers |

> [!WARNING]
> The storage role refuses disks that carry a filesystem or pool label.
> Wipe them yourself first.

## Set up

The host runs Proxmox VE, with root SSH access for your key. From
`ansible/`:

```sh
ansible-playbook playbooks/site.yml --limit proxmox
```

This also clones and starts every VM and container in the inventory.

> [!IMPORTANT]
> With passthrough devices listed, the first run reboots the host, and the
> host needs one cold power cycle afterwards
> ([README, step 4](../../README.md#step-4-optional-power-cycle-the-host)).

## Addresses and ports

The web UI is at `https://proxmox.<domain>`.

| Port | For |
|---|---|
| 22/tcp | SSH |
| 443/tcp | web UI and API, with a Let's Encrypt certificate |
| 8006/tcp | web UI and API, with Proxmox's own certificate; also open to the monitoring VM, which reads the API ([monitoring](monitoring.md)) |
| 9100/tcp | metrics, for the monitoring VM only |

## Operating

| To | Do |
|---|---|
| add a machine | add it to `vms` or `containers` in `inventory/hosts.yml`, give it a `host_vars` file ([its settings](proxmox-machines.md)), run the playbook |
| change one machine | run the playbook with `--limit srv1,<machine>`: the host sets up only that machine, then the machine's own plays run |
| keep a machine switched off | set `running: false` in its `host_vars` |
| remove a machine | take it out of `inventory/hosts.yml` and run the playbook |

> [!CAUTION]
> A machine that is taken out of the inventory is destroyed with its disks
> on the next run.
