# Git

[![Forgejo](https://img.shields.io/badge/Forgejo-FB923C?logo=forgejo&logoColor=white)](https://forgejo.org)

Forgejo on the LAN, where the work is done, and a second Forgejo for the
repositories that are shown to the world. The first pushes chosen
repositories to the second, which never reaches the LAN.

```mermaid
flowchart LR
  you([you, on the LAN]) -->|web, git| forgejo[forgejo-git]
  forgejo -->|push, port 80| egress[git-mirror-egress]
  subgraph isolated network
    mirror[git-mirror]
  end
  egress --> mirror
  visitor([visitor]) -.->|read and clone, not yet| egress
```

## Machines

| Machine | Address | Is |
|---|---|---|
| forgejo-git | 10.0.1.110 | the LAN's Forgejo, in a container |
| git-mirror | 10.250.112.111 | the mirror, a VM on an isolated network of its own |
| git-mirror-egress | 10.0.1.112 | that VM's only way in and out. It passes one port on, from forgejo-git only |

> [!NOTE]
> Nobody outside the house reaches the mirror yet.

## Settings

Write these with `sops edit` ([secrets](../secrets.md)), under
`ansible/inventory/group_vars/`:

| File | Variable | Is |
|---|---|---|
| `forgejo/secrets.sops.yaml` | `forgejo_admin_email`, `forgejo_admin_password` | the admin of forgejo-git. Without them, make the admin by hand |
| `forgejo/secrets.sops.yaml` | `forgejo_users` | your accounts: name, email and password. Every account needs its own address |
| `mirror/secrets.sops.yaml` | `forgejo_admin_email`, `forgejo_admin_password` | the admin of git-mirror, which also receives what is pushed |
| `all/secrets.sops.yaml` | `homelab_monitoring_tokens` | add a token for `git-mirror` and for `git-mirror-egress` |

Organisations are listed in `forgejo_organisations`, in `forgejo/main.yml`
and `mirror/main.yml`.

## Set up

From `ansible/`. Only the LAN's Forgejo:

```sh
ansible-playbook playbooks/site.yml --limit forgejo-git
```

With the mirror, which needs its network and VMs made on the host:

```sh
ansible-playbook playbooks/site.yml
```

Then make the token forgejo-git pushes with. It is shown once:

```sh
ssh -J ubuntu@10.0.1.112 ubuntu@10.250.112.111 sudo docker exec --user git forgejo forgejo admin user generate-access-token --username sysadmin --token-name push --scopes write:repository --raw
```

## Addresses and ports

| Name | Opens |
|---|---|
| `https://forgejo.<domain>` | the LAN's Forgejo |
| `http://mirror.<domain>` | the mirror, for forgejo-git only |

| Machine | Port | For |
|---|---|---|
| forgejo-git | 22/tcp | SSH to the container |
| forgejo-git | 443/tcp | web UI and clone over HTTPS |
| forgejo-git | 2222/tcp | clone over SSH |
| git-mirror-egress | 22/tcp | SSH |
| git-mirror-egress | 80/tcp | pushes to git-mirror, from forgejo-git only |
| git-mirror | 22/tcp | SSH, from git-mirror-egress only |
| git-mirror | 80/tcp | pushes, from forgejo-git only |

## Operating

### What a visitor of the mirror can do

Read and clone, over the web. Signing in, the API and pushing answer only
to forgejo-git (`forgejo_trusted_addresses`); for anyone else they do not
exist. Issues, pull requests, wikis, packages, actions, sign-up and git
over SSH are off (`group_vars/mirror/main.yml`).

### Publish a repository

In the LAN's Forgejo, in the repository's settings, under Mirror settings,
add a push mirror:

| Field | Value |
|---|---|
| Git remote repository URL | `http://mirror.<domain>/<owner>/<repository>.git` |
| Username | `sysadmin` |
| Password | the token |

`<owner>` is `sysadmin`, or an organisation from `forgejo_organisations`
in `group_vars/mirror/main.yml`. The first push makes the repository on
the mirror, and makes it public. A second push mirror, to GitHub, goes in
the same place.

### Open the mirror's own pages

Through a tunnel to Forgejo itself, past the rules for visitors:

```sh
ssh -J ubuntu@10.0.1.112 -L 3000:127.0.0.1:3000 ubuntu@10.250.112.111
```

Then open `http://localhost:3000`.
