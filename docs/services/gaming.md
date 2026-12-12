# Gaming

[![Steam](https://img.shields.io/badge/Steam-000000?logo=steam&logoColor=white)](https://store.steampowered.com)
[![Sunshine](https://img.shields.io/badge/Sunshine-game_streaming-F5A623)](https://app.lizardbyte.dev/Sunshine/)

Steam on a VM with the host's GPU, streamed to
[Moonlight](https://moonlight-stream.org) clients by Sunshine.

## Machines

| Machine | Address | Runs |
|---|---|---|
| arcade | 10.0.1.160 | a desktop that logs in on its own, Steam and Sunshine. Also [Jellyfin](media.md) |

## Settings

Under `ansible/inventory/`:

| File | Variable | Set to |
|---|---|---|
| `group_vars/gaming.yml` | `desktop_force_connector` | the connector to force on, or empty with a dummy High-Definition Multimedia Interface (HDMI) plug attached |
| `group_vars/gaming.yml` | `desktop_gpu_bus_id`, `sunshine_adapter` | the GPU's address inside the VM, from `lspci` |
| `host_vars/arcade.yml` | `restart_on_change` | `true` when your card resets cleanly |

> [!NOTE]
> `restart_on_change` is `false` because my card cannot be reset. Changed
> VM settings then wait for the next cold power cycle of the host.

## Set up

From `ansible/`:

```sh
ansible-playbook playbooks/site.yml --limit arcade
```

Then:

1. In Steam, under Settings, Storage, make the games share the default
   library, so installs go to the pool.
2. Open `https://gaming.<domain>` and pair your Moonlight client.

## Addresses and ports

| Name | Opens |
|---|---|
| `https://gaming.<domain>` | Sunshine's web UI, for pairing |

| Port | For |
|---|---|
| 443/tcp | Sunshine web UI, through Caddy |
| 47990/tcp | Sunshine web UI, with its own certificate |
| 47984/tcp, 47989/tcp | pairing and control (Moonlight) |
| 48010/tcp | Real-Time Streaming Protocol (RTSP) |
| 47998-48000/udp | video, control and audio streams |
