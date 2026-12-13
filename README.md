# homelab-VMs

[![Analysis](https://github.com/Ricardo-van-Aken/homelab-VMs/actions/workflows/analysis.yml/badge.svg?branch=main)](https://github.com/Ricardo-van-Aken/homelab-VMs/actions/workflows/analysis.yml)
[![Molecule](https://github.com/Ricardo-van-Aken/homelab-VMs/actions/workflows/molecule.yml/badge.svg?branch=main)](https://github.com/Ricardo-van-Aken/homelab-VMs/actions/workflows/molecule.yml)
[![ansible-lint](https://img.shields.io/badge/ansible--lint-production-EE0000?logo=ansible&logoColor=white)](https://ansible.readthedocs.io/projects/lint/)
[![License](https://img.shields.io/github/license/Ricardo-van-Aken/homelab-VMs)](LICENSE)

[![Ansible](https://img.shields.io/badge/Ansible-EE0000?logo=ansible&logoColor=white)](https://www.ansible.com)
[![OpenTofu](https://img.shields.io/badge/OpenTofu-FFDA18?logo=opentofu&logoColor=black)](https://opentofu.org)
[![Proxmox VE 9.2](https://img.shields.io/badge/Proxmox_VE-9.2-E57000?logo=proxmox&logoColor=white)](https://www.proxmox.com)
[![Ubuntu 26.04](https://img.shields.io/badge/Ubuntu-26.04_LTS-E95420?logo=ubuntu&logoColor=white)](https://releases.ubuntu.com/26.04/)
[![Docker](https://img.shields.io/badge/Docker-0db7ed?logo=docker&logoColor=white)](https://www.docker.com)

My homelab as code: a Proxmox host, the Virtual Machines (VMs) and
containers on it, a Raspberry Pi beside it, and rented servers. Ansible
sets the machines up; OpenTofu makes what is rented.

## Services

| Service | Machines | What it is |
|---|---|---|
| [Proxmox](docs/services/proxmox.md) | srv1 | the host: storage, networks, firewall, and every VM and container |
| [DNS and VPN](docs/services/dns-and-vpn.md) | dns, pi1 | Pi-hole and WireGuard, with the Raspberry Pi as fallback |
| [Git](docs/services/git.md) | forgejo-git, git-mirror, git-mirror-egress | Forgejo, and a second one for the repositories shown to the world |
| [Media](docs/services/media.md) | arcade, nas | Jellyfin, and Samba shares to fill its library |
| [Gaming](docs/services/gaming.md) | arcade | Steam, streamed to Moonlight clients by Sunshine |
| [Recipes](docs/services/recipes.md) | recipes | Mealie, the household cookbook |
| [Monitoring](docs/services/monitoring.md) | monitoring | Grafana, with the metrics and logs of every machine |
| [Torrent](docs/services/torrent.md) | torrent, torrent-egress | an isolated VM behind a VPN provider; nothing installed yet |
| [Minecraft](docs/services/minecraft.md) | minecraft-server1, its egress, relay and standby | a modded server for Java and Bedrock players; switched off |
| [Sandbox](docs/services/sandbox.md) | sandbox | a container with a test page |

Every web User Interface (UI) is served over HTTPS by a Caddy on its
machine, with Let's Encrypt certificates proven through the domain's
Domain Name System (DNS) records. 

Other guides: [secrets](docs/secrets.md),
[cloud resources](docs/cloud-resources.md),
[development](docs/development.md).

## Prerequisites

For the [full setup](#full-setup). A single service needs less: see its
guide.

**Host Hardware**
* A host running Proxmox Virtual Environment (PVE) (I have Proxmox VE 9.2.*)
* A Central Processing Unit (CPU) and board that support Input-Output Memory Management Unit (IOMMU) (Intel VT-d or AMD-Vi).
* Empty disks for the Zettabyte File System (ZFS) pool, two for a mirror
  (Redundant Array of Independent Disks level 1, RAID1).
* A Graphics Processing Unit (GPU) the host can spare.

**Host Basic Input/Output System (BIOS)**
* Virtualisation enabled (Intel VT-x or AMD-V).
* IOMMU enabled (Intel VT-d or AMD-Vi).

**Access**
* Root Secure Shell (SSH) access on the Proxmox host. We have several roles for configuration
  of the proxmox host, including setting up GPU passthrough, storage pools,
  cloud-init templates, and VMs. This requires shell access on the host.
* Physical access to the host to power cycle it once.

**Your machine**
* ansible-core, or Docker.
* [SOPS](https://github.com/getsops/sops) and
  [age](https://github.com/FiloSottile/age), for the secrets.
* [OpenTofu](https://opentofu.org/docs/intro/install/) 1.13.9,
  only for the rented servers and the Forgejo organisation.

## Full setup

Run the playbooks from `ansible/`, with ansible-core installed:

```sh
cd ansible
```

### Optional: run from the Docker image

The image has ansible-core and the Galaxy dependencies, so it replaces
step 1. From the repository's root:

```sh
docker build -t ansible-runtime:local --target runtime -f docker/ansible/runtime/Dockerfile .
```

The container uses your SSH agent, at a fixed path on macOS and at your own
socket on Linux:

```sh
agent=$SSH_AUTH_SOCK; [ "$(uname)" = Darwin ] && agent=/run/host-services/ssh-auth.sock
```

```sh
docker run --rm -it -v "$PWD:/work" -w /work/ansible \
  -v "$agent:/ssh-agent" -e SSH_AUTH_SOCK=/ssh-agent \
  -e SOPS_AGE_KEY \
  ansible-runtime:local
```

> [!NOTE]
> Load your SSH key (`ssh-add -l` lists it) and unlock the SOPS key
> ([secrets](docs/secrets.md)) in that terminal first.

### Step 1: install the Galaxy dependencies

```sh
ansible-galaxy install -r requirements.yml
```

### Step 2: change the variables

Go through the files in `ansible/inventory/` and change the values to
yours; every variable is explained where it is set. A machine's address,
cores and memory are in `host_vars/<machine>.yml`, a service's settings in
`group_vars/<service>/`. Each [service's guide](#services) lists what it
needs.

The files ending in `.sops.yaml` and `.sops.json` are my secrets, encrypted
for my key. Delete them and make your own: [secrets](docs/secrets.md).

> [!WARNING]
> Every key in the `ssh_keys_authorized` list can log in to your Proxmox
> host and VMs. Put your own public keys in it, in
> `inventory/group_vars/all/identity.sops.yaml`.
>
> You already need SSH access to the Proxmox host, so the public key you use
> for that works here too.

### Step 3: set up the Proxmox host

```sh
ansible-playbook playbooks/site.yml --limit proxmox
```

This configures the host (with GPU passthrough it reboots once), builds the
template, and clones and starts every VM in the inventory.

### Step 4 (optional): power cycle the host

Only with GPU passthrough. Before the passthrough setup the host
initialised the card, and such a card keeps that state across reboots. The
VM's driver then cannot load its firmware. Losing power once resets it.

Shut down the VMs, power the host off, wait until it is fully off, and power
it on again. GPUs with a function-level reset are reset by the host and skip
this step.

> [!NOTE]
> This has been tested with an AMD Radeon R9 380X (Tonga), which has no
> function-level reset and needs this step. I don't know how this will work
> for other GPUs.

### Step 5: set up the VMs

The other VMs resolve names through the dns VM, so it goes first:

```sh
ansible-playbook playbooks/site.yml --limit dns
```

```sh
ansible-playbook playbooks/site.yml --limit vms:containers
```

Then make your router hand out `10.0.1.100` (the dns VM) as the DNS
server. A router that cannot:
[DNS and VPN](docs/services/dns-and-vpn.md#a-router-that-cannot-hand-out-the-pi-holes).

> [!TIP]
> A run that says it failed to get the data key means the SOPS key is not
> unlocked in that terminal ([secrets](docs/secrets.md)).

### Step 6 (optional): set up the Raspberry Pi

The Raspberry Pi adds a second DNS server and a second VPN, for when the
Proxmox host and its VMs are down. To leave it out completely, remove
`pi1` from `inventory/hosts.yml`.

The first run gives the Pi its fixed address (`host_vars/pi1.yml`), so it
needs the Pi's current address:

```sh
ansible-playbook playbooks/site.yml --limit pi1 -e static_address_current=<current address>
```

Then, in your router:
* DNS: add `10.0.1.101` as a second DNS server.
* VPN: forward User Datagram Protocol (UDP) port `51821` to `10.0.1.101:51821`.

### Step 7 (optional): HTTPS

Every web UI gets a Let's Encrypt certificate, proven through your DNS
provider's Application Programming Interface (API), so nothing has to be
reachable from the internet.

| File, under `inventory/group_vars/` | Variable | Set to |
|---|---|---|
| `all/main.yml` | `caddy_https` | `true` |
| `all/main.yml` | `caddy_dns_provider`, `caddy_dns_plugin` | your provider's [caddy-dns](https://github.com/caddy-dns) plugin |
| `all/secrets.sops.yaml` | `caddy_dns_token` | an API token of that provider |
| `all/secrets.sops.yaml` | `caddy_acme_email` | your address |
| `proxmox.yml` | `pve_webui_dns_api`, `pve_webui_dns_data` | the same provider, as Proxmox names it |

```sh
ansible-playbook playbooks/site.yml
```

The Proxmox web UI is then at `https://proxmox.<domain>`.

---

> [!NOTE]
> Much of the code and documentation in this repository was generated with
> Artificial Intelligence (AI) assistance and then reviewed, tested and
> adjusted by hand.
