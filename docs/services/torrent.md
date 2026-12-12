# Torrent

A VM on an isolated network of its own, whose only way out is a VPN
provider's WireGuard tunnel.

> [!NOTE]
> Nothing is installed on torrent yet, and every play skips it until its
> tunnel is filled in.

## Machines

| Machine | Address | Is |
|---|---|---|
| torrent | 10.250.151.150 | the isolated VM, with a 500 GB disk for downloads |
| torrent-egress | 10.0.1.151 | that VM's only way in and out |

## Settings

From the VPN provider's WireGuard config for this device, in
`ansible/inventory/host_vars/torrent-egress/`:

| File | Variable | Config line |
|---|---|---|
| `main.yml` | `egress_vpn_address` | `[Interface] Address` |
| `main.yml` | `egress_vpn_peer_public_key` | `[Peer] PublicKey` |
| `main.yml` | `egress_vpn_endpoint` | `[Peer] Endpoint` |
| `secrets.sops.yaml` | `egress_vpn_private_key` | `[Interface] PrivateKey`, when the provider made the key pair ([secrets](../secrets.md)) |

Without a private key, torrent-egress makes its own key pair and the play
shows the public key to give the provider.

## Set up

From `ansible/`:

```sh
ansible-playbook playbooks/site.yml --limit srv1,torrent-egress,torrent
```

## Addresses and ports

| Machine | Port | For |
|---|---|---|
| torrent-egress | 22/tcp | SSH |
| torrent-egress | 9101/tcp | torrent's metrics, for the monitoring VM only |
| torrent | 22/tcp | SSH, from torrent-egress only |

## Operating

SSH to torrent goes through its egress VM:

```sh
ssh -J ubuntu@10.0.1.151 ubuntu@10.250.151.150
```
