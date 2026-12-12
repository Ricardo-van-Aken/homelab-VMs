# Development

Where things are, what each role does, and how to test a change. The
conventions are in [`rules/`](../rules/), indexed in
[AGENTS.md](../AGENTS.md).

## Layout

```text
.
├── ansible/
│   ├── ansible.cfg          inventory, role and collection search paths
│   ├── requirements.yml     Galaxy roles and collections
│   ├── inventory/
│   │   ├── hosts.yml        machines by kind, and one group per service
│   │   ├── group_vars/      a service's settings; with secrets, a directory:
│   │   │                    main.yml and secrets.sops.yaml
│   │   └── host_vars/       a machine's address and hardware
│   ├── playbooks/site.yml   maps groups to roles
│   ├── filter_plugins/      Python filters for the inventory and the pve_* roles
│   ├── roles/
│   │   ├── proxmox/         the Proxmox host
│   │   ├── common/          building blocks any machine may use
│   │   └── services/        one role per service
│   └── molecule/            one test scenario per container-testable role
├── terraform/
│   ├── stacks/              one directory per purpose, each applied on its own
│   ├── modules/             building blocks the stacks share
│   └── secrets/             what OpenTofu logs in with, encrypted with SOPS
├── docker/                  images, one directory per tool
│   └── ansible/             analysis, runtime, molecule-target
├── docs/                    guides; one per service in services/
├── rules/                   conventions, indexed in AGENTS.md
├── .config/molecule/        settings shared by every scenario
└── .github/                 workflows, their scripts, Renovate
```

## Images

Built from the repository's root; `.dockerignore` limits what a build sees.

| Directory under `docker/ansible/` | Image | For |
|---|---|---|
| `analysis/` | `ansible-analysis` | yamllint, ansible-lint and the syntax check |
| `runtime/`, target `runtime` | `ansible-runtime` | running the playbooks |
| `runtime/`, target `molecule` | `ansible-molecule` | running Molecule scenarios |
| `molecule-target/` | `molecule-target` | the machine a scenario sets up: Ubuntu 26.04 with systemd and python3 |

## Testing

Roles that can run in a container have a Molecule scenario under
`ansible/molecule/`. Build the target once, from the repository's root:

```sh
docker build -t molecule-target:local docker/ansible/molecule-target
```

Then run a scenario from the molecule image:

```sh
docker run --rm -it --user root -v "$PWD:/work" -w /work/ansible \
  -v /var/run/docker.sock:/var/run/docker.sock \
  ghcr.io/ricardo-van-aken/homelab-vms/ansible-molecule:<tag> \
  molecule test --scenario-name base
```

| Scenario | Checks |
|---|---|
| base | |
| gpu | package-level checks; no GPU in the instance |
| steam | needs an amd64 host (i386 packages) |
| jellyfin | logs in as the admin the role made; the libraries and extra user exist |
| forgejo | admin and regular user exist, public registration is blocked |
| samba | logs in as `media` and copies a file to the share; Jellyfin owns the file afterwards |
| mealie | a visit without credentials lands on the shared account through a reverse proxy (Caddy) |
| pihole | a local record and a public name resolve; the admin password logs in through Caddy |
| wireguard | wg-easy runs with the tunnel published and the UI behind Caddy. Needs the WireGuard module on the host running the instance |
| minecraft | the server starts with every mod loaded and Geyser listening; a player is whitelisted on the running server. Agrees to Mojang's EULA, and downloads about 1.5 GB |
| grafana | the agent's metrics and the logs of the same instance are read back through Grafana |

## Roles

In the order the playbook runs them.

| Role | Purpose |
|---|---|
| run_groups | puts the stopped and the isolated machines in groups, which the plays' `hosts:` lines use |
| ssh_keys | lets the public keys in `ssh_keys_authorized` log in |
| pve_passthrough | Proxmox host: IOMMU, vfio binding, driver blacklist, console |
| pve_storage | Proxmox host: ZFS pools, datasets, virtiofs mappings |
| pve_network | Proxmox host: bridges for the isolated networks |
| pve_template | Proxmox host: Ubuntu cloud-init template VMs are cloned from |
| pve_firewall | Proxmox host: its own firewall, and one rule file per VM |
| pve_vms | Proxmox host: clones and reconciles the VMs in the inventory, and destroys the ones it made that left it |
| pve_containers | Proxmox host: the same for the containers in the inventory, all unprivileged, with host datasets as directories |
| pve_metrics | Proxmox host: a read-only API user and token, for the exporter on the monitoring VM |
| pve_webui | Proxmox host: its web UI on port 443, with a Let's Encrypt certificate |
| static_address | Raspberry Pi: fixed address on its NetworkManager connection |
| host_firewall | Raspberry Pi: nftables firewall that drops what is not listed |
| vm_base | VM: waits for cloud-init, guest agent where Proxmox gives the VM one |
| base | every VM and Pi: unattended upgrades with a restart at night where `base_reboot_time` is set, timezone |
| pi_base | Raspberry Pi: desktop off, least memory for graphics, Bluetooth and Wi-Fi off, unused services stopped |
| shares | mounts the VM's virtiofs shares from `pve_vm.shares` |
| tunnel_key | makes a WireGuard key pair on a machine and reads its public half; used by both ends of a tunnel |
| relay | public end of an egress VM's tunnel, on a rented server: passes chosen ports down the tunnel and lets the tunnel's traffic out under its own address |
| egress | gateway of one isolated network: forwards it into a WireGuard tunnel and nowhere else, and passes chosen ports back in |
| minecraft | Minecraft compose stack: Fabric server with checksummed mods, Bedrock players through Geyser, whitelist only, backups |
| gpu | firmware, userspace and i386 packages for `gpu_vendors` |
| desktop | Xorg + LightDM autologin + openbox session for `gamer` |
| steam | Steam with i386 libraries, gamemode, mangohud; client installed up front, games share registered as a library |
| sunshine | Sunshine .deb, config, apps, user service; web UI behind Caddy |
| caddy | reverse proxy with HTTPS (Let's Encrypt, DNS challenge), one site file per service; pulled in by the web service roles |
| jellyfin | Jellyfin compose stack, GPU node; wizard, libraries, users via API |
| forgejo | Forgejo compose stack (sqlite, closed registration, admin, users and organisations); optionally read-only for everyone but the listed addresses |
| samba | SMB shares of the mounted media datasets |
| mealie | Mealie behind a Caddy proxy that signs the LAN in as one shared account; admin takeover, accounts and public access via API |
| pihole | Pi-hole compose stack with local records from the inventory, admin UI behind Caddy; frees port 53 from systemd-resolved |
| wireguard | wg-easy compose stack: WireGuard with a web UI behind Caddy |
| whoami | a test page behind Caddy, to try out a machine or a container |
| grafana | Grafana compose stack with Prometheus, which reads every machine's metrics, and Loki, which takes their logs with a token per machine; dashboards from the role's files, web UI behind Caddy |
| alloy | Grafana Alloy: offers a machine's metrics and per-program CPU and memory to the monitoring VM, and sends it the logs |

One external role, pinned in `requirements.yml` and baked into the
images: `geerlingguy.docker`, the Docker engine and compose plugin.
