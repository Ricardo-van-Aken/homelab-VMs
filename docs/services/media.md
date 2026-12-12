# Media

[![Jellyfin](https://img.shields.io/badge/Jellyfin-00A4DC?logo=jellyfin&logoColor=white)](https://jellyfin.org)
[![Samba](https://img.shields.io/badge/Samba-SMB_shares-A80030)](https://www.samba.org)

Jellyfin plays the movies, series and music on the host's storage pool,
with hardware transcoding. Samba shares the same folders, to fill the
library from a laptop.

## Machines

| Machine | Address | Runs |
|---|---|---|
| arcade | 10.0.1.160 | Jellyfin, with the host's GPU passed through |
| nas | 10.0.1.120 | Samba: Server Message Block (SMB) shares of the movies, series and music datasets |

arcade also runs the games; its GPU settings are in [gaming](gaming.md).

## Settings

Write the secrets with `sops edit` ([secrets](../secrets.md)), under
`ansible/inventory/group_vars/`:

| File | Variable | Is |
|---|---|---|
| `jellyfin/secrets.sops.yaml` | `jellyfin_admin_password` | the admin's password. Empty: do the setup wizard in the browser |
| `jellyfin/secrets.sops.yaml` | `jellyfin_users` | extra users |
| `jellyfin/main.yml` | `jellyfin_libraries` | the libraries and their folders |
| `samba/secrets.sops.yaml` | `samba_password` | the password of the share's user, `media`. Set once |

## Set up

From `ansible/`:

```sh
ansible-playbook playbooks/site.yml --limit arcade
```

```sh
ansible-playbook playbooks/site.yml --limit nas
```

The role runs Jellyfin's setup wizard: admin, users, libraries and
hardware transcoding.

> [!NOTE]
> The first run of arcade installs GPU firmware and reboots once, as does
> any run that finds the GPU driver not yet bound.

## Addresses and ports

| Name | Opens |
|---|---|
| `https://jellyfin.<domain>` | Jellyfin |
| `smb://samba.<domain>/movies`, `/series`, `/music` | the shares, as user `media` |

| Machine | Port | For |
|---|---|---|
| arcade | 22/tcp | SSH |
| arcade | 443/tcp | Jellyfin web UI |
| arcade | 8096/tcp | Jellyfin, for the apps |
| arcade | 7359/udp | Jellyfin client auto-discovery |
| arcade | 1900/udp | Jellyfin Digital Living Network Alliance (DLNA) |
| nas | 22/tcp | SSH |
| nas | 445/tcp | SMB shares |

## Operating

| To | Do |
|---|---|
| add media | copy it to a share. It shows up in Jellyfin on the next scan |
| change the share's password | `sudo smbpasswd media` on nas |
