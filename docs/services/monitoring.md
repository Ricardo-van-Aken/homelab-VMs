# Monitoring

[![Grafana](https://img.shields.io/badge/Grafana-F46800?logo=grafana&logoColor=white)](https://grafana.com)
[![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?logo=prometheus&logoColor=white)](https://prometheus.io)
[![Loki](https://img.shields.io/badge/Loki-logs-F46800?logo=grafana&logoColor=white)](https://grafana.com/oss/loki/)

Grafana, with the metrics and logs of every machine. An agent (Grafana
Alloy) on each machine offers its metrics to Prometheus and sends its logs
to Loki. An exporter asks the Proxmox host which VMs and containers run,
what each is given, and how full the storage is.

## Machines

| Machine | Address | Runs |
|---|---|---|
| monitoring | 10.0.1.140 | Grafana, Prometheus, Loki and the Proxmox exporter |
| every machine | | the agent |
| srv1 | 10.0.1.200 | the API the exporter reads, with a token that can change nothing |

## Settings

Write these with `sops edit` ([secrets](../secrets.md)), under
`ansible/inventory/group_vars/`:

| File | Variable | Is |
|---|---|---|
| `grafana/secrets.sops.yaml` | `grafana_admin_password` | the password of `admin`. Grafana takes it at its first start only |
| `all/secrets.sops.yaml` | `homelab_monitoring_tokens` | one random token per machine, by its inventory name |

`grafana_machines`, the machines that are watched, is made from the
inventory. An entry has:

| Key | Is |
|---|---|
| `name` | the name the machine has in Grafana |
| `address`, `port` | where Prometheus reads the agent |
| `vmid` | optional: its number on the Proxmox host, which reports its machines by number |
| `also` | optional: a program's own metrics pages at the same address, each with a `job` and a `port` |

A page in `also` can set an `interval`, how often it is read (default
`30s`), and a `limit`, the series one reading may hold (default
`grafana_metrics_limit`).

`grafana_proxmox`, the Proxmox hosts the exporter reads, is made from the
inventory too. An entry has:

| Key | Is |
|---|---|
| `name` | the name the host has in Grafana |
| `address` | the name or address its API is asked at, on port 8006 |
| `verify_tls` | `false`: its certificate is not checked. Default `true` |
| `token_host` | its name in this inventory: the token it made is read there |
| `token` | the token's value, for a host that is not in this inventory |

No token is written by hand. The Proxmox host makes the user
`prometheus@pve`, with Proxmox's read-only role `PVEAuditor`, and a token
for it, and keeps the value in a file only root reads.

## Set up

From `ansible/`, the Proxmox host first, which makes its token:

```sh
ansible-playbook playbooks/site.yml --limit srv1,monitoring
```

Then put the agent on the other machines:

```sh
ansible-playbook playbooks/site.yml
```

## Addresses and ports

Grafana is at `https://grafana.<domain>`; sign in as `admin`.

| Machine | Port | For |
|---|---|---|
| monitoring | 22/tcp | SSH |
| monitoring | 443/tcp | Grafana |
| monitoring | 3100/tcp | logs, sent over HTTPS by every agent with its token |
| every machine | 9100/tcp | the agent's metrics, for the monitoring VM only |
| srv1 | 8006/tcp | the Proxmox API, for the exporter on the monitoring VM |

> [!NOTE]
> No machine can pass for another. Metrics are named by the address they
> are read from, and logs are filed under the machine whose token came
> with them.

## Operating

The dashboards follow the files in the role, so Grafana shows them as
read-only.

| Dashboard | Shows |
|---|---|
| Machines | all machines compared: the share of memory and CPU in use, and network traffic |
| Node | what the memory and CPU of a physical machine go to: each VM, and the machine itself |
| Proxmox | what the host says about its VMs and containers: which run, which are kept off, which are down, what each is given, and how full each storage is |
| One machine | CPU, memory, network, file cache, the programs that use the most, and the logs |
| Minecraft | what the game uses and tracks: Java's memory and CPU, players, entities, loaded chunks, time per tick |
| Minecraft players | the players ranked by deaths, blocks mined, mobs killed, food eaten and time played |

`grafana_service_accounts` makes accounts for programs that read Grafana
through its API. Make a token for one in Grafana, under Administration,
Users and access, Service accounts.
