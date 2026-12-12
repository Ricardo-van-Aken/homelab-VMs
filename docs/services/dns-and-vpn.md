# DNS and VPN

[![Pi-hole](https://img.shields.io/badge/Pi--hole-96060C?logo=pihole&logoColor=white)](https://pi-hole.net)
[![WireGuard](https://img.shields.io/badge/WireGuard-88171A?logo=wireguard&logoColor=white)](https://www.wireguard.com)

Pi-hole resolves a name for every machine and service and blocks ads.
WireGuard, with wg-easy's web UI, is the way into the LAN from outside.
Both run twice, so they survive the Proxmox host being down.

## Machines

| Machine | Address | Is |
|---|---|---|
| dns | 10.0.1.100 | the main DNS server and VPN, a VM |
| pi1 | 10.0.1.101 | the fallback for both: a Raspberry Pi 3 Model B+ with its own VPN clients |

## Settings

Under `ansible/inventory/`. Write the secrets with `sops edit`
([secrets](../secrets.md)):

| File | Variable | Set to |
|---|---|---|
| `group_vars/all/identity.sops.yaml` | `homelab_domain` | your domain. Every machine and service becomes a subdomain of it |
| `group_vars/pihole/secrets.sops.yaml` | `pihole_web_password` | the password of the Pi-hole admin UI |
| `group_vars/wireguard/secrets.sops.yaml` | `wireguard_admin_password` | the password of the wg-easy UI |
| `group_vars/wireguard/main.yml` | `wireguard_public_host` | your public address, or a public name that points at it |
| `group_vars/pis.yml` | `ansible_user` | the Pi's user |
| `host_vars/pi1.yml` | `static_address_ip` | the Pi's fixed address, outside your router's DHCP pool |

## Set up

The Pi runs Raspberry Pi OS (64-bit), with SSH enabled and your public key
installed. From `ansible/`:

```sh
ansible-playbook playbooks/site.yml --limit dns
```

The first run gives the Pi its fixed address, so it needs the Pi's current
address:

```sh
ansible-playbook playbooks/site.yml --limit pi1 -e static_address_current=<current address>
```

Then, in your router:

| Setting | Value |
|---|---|
| DNS servers handed out by the Dynamic Host Configuration Protocol (DHCP) | `10.0.1.100`, then `10.0.1.101` |
| forward UDP port `51820` | to `10.0.1.100` |
| forward UDP port `51821` | to `10.0.1.101:51821` |

### A router that cannot hand out the Pi-holes

Some routers only hand out themselves as DNS server; an Apple AirPort
does. Then the Pi-holes hand out the addresses, which is how this
repository is set. With a router that can, remove the two ranges instead.

1. Set `pihole_dhcp_start` and `pihole_dhcp_end` in `host_vars/dns.yml` and
   `host_vars/pi1.yml` to two ranges that do not overlap.
2. Set `pihole_dhcp_router` and `pihole_dhcp_dns` in
   `group_vars/pihole/main.yml` to your router and your Pi-holes.
3. Run the playbook for `dns` and `pi1`.
4. Turn the router's own DHCP server off.

> [!NOTE]
> pi1 answers a few seconds late (`pihole_dhcp_reply_delay`), so it only
> hands out addresses while dns is down.

> [!TIP]
> An AirPort cannot turn DHCP off while it shares one address. Shrink its
> range to a single address outside the Pi-holes' ranges, and reserve that
> address for a hardware address no device has.

## Addresses and ports

The Pi-holes build the names from the inventory, under `homelab_domain`.
They resolve on the LAN and through the VPN only.

| Name | Points at |
|---|---|
| `<machine>` | every machine, for SSH |
| `<service>` | a service on one machine: `forgejo.<domain>` |
| `<machine>.<service>` | a service on several machines: `dns.pihole.<domain>` |

| Name | Opens |
|---|---|
| `https://dns.pihole.<domain>/admin`, `https://pi1.pihole.<domain>/admin` | Pi-hole admin |
| `https://dns.wireguard.<domain>`, `https://pi1.wireguard.<domain>` | wg-easy |
| `wg-easy.<domain>` | public, in the domain's zone: your public address, for the VPN |

| Machine | Port | For |
|---|---|---|
| both | 22/tcp | SSH |
| both | 53/tcp, 53/udp | DNS |
| both | 67/udp | DHCP |
| both | 443/tcp | Pi-hole admin and wg-easy |
| dns | 51820/udp | WireGuard, forwarded by the router |
| pi1 | 51821/udp | WireGuard, forwarded by the router |

## Operating

Add VPN devices in the wg-easy UI. Each of the two has its own clients.

New clients get the two Pi-holes as DNS servers (`wireguard_client_dns`),
so homelab names resolve through the tunnel.

> [!NOTE]
> wg-easy takes its settings from Ansible on its first start only. On an
> instance that is already set up, change them in its web UI.
