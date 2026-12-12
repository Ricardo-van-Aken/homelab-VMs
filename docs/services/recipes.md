# Recipes

[![Mealie](https://img.shields.io/badge/Mealie-recipes-E58325)](https://mealie.io)

Mealie, the household's recipe manager and meal planner. Everyone on the
LAN reads and edits without signing in.

## Machines

| Machine | Address | Runs |
|---|---|---|
| recipes | 10.0.1.130 | Mealie, in a container |

## Settings

Write these with `sops edit` ([secrets](../secrets.md)), in
`ansible/inventory/group_vars/mealie/secrets.sops.yaml`:

| Variable | Is |
|---|---|
| `mealie_admin_password` | the admin's password |
| `mealie_proxy_secret` | any long random string |

## Set up

From `ansible/`:

```sh
ansible-playbook playbooks/site.yml --limit recipes
```

## Addresses and ports

Mealie is at `https://mealie.<domain>`.

| Port | For |
|---|---|
| 22/tcp | SSH |
| 443/tcp | Mealie web UI and API |

## Operating

Everyone on the LAN is signed in as the shared `family` account. To use
the admin account, log out from the menu and sign in on the page that
follows.
