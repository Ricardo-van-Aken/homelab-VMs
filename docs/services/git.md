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
| `forgejo/names.sops.yaml` | `forgejo_accounts` | the regular accounts, each under a short handle of your choice, such as `own-user`. OpenTofu reads this file too, so no credential goes in it |
| `forgejo/secrets.sops.yaml` | `forgejo_account_secrets` | under the same handle, each account's `email` and `password`. Every account needs its own address |
| `mirror/secrets.sops.yaml` | `forgejo_admin_email`, `forgejo_admin_password` | the admin of git-mirror, which also receives what is pushed |
| `all/secrets.sops.yaml` | `homelab_monitoring_tokens` | add a token for `git-mirror` and for `git-mirror-egress` |

An account in `forgejo_accounts`:

| Key | Default | Is |
|---|---|---|
| `name` | | the account's name |
| `ssh_keys_authorized` | `false` | `true`: the account gets the keys in `ssh_keys_authorized`. One account only, as Forgejo keeps a key on one account |
| `ssh_keys` | none | further public keys of the account, each with a comment at its end |

The organisation on the LAN's Forgejo and its repositories are made with
OpenTofu, in the stack `terraform/stacks/git`. Write these with
`sops edit`, under `terraform/secrets/`:

| File | Variable | Is |
|---|---|---|
| `names.sops.yaml` | `forgejo_organisation` | the organisation's name. No account may have the same name |
| `credentials.sops.yaml` | `forgejo_token` | an access token of your own account, which becomes the organisation's owner |

The repositories are listed by name in `repositories`, in the stack's
`terraform.tfvars`:

| Key | Default | Is |
|---|---|---|
| `description` | empty | the line under the repository's name |
| `private` | `true` | `false`: anyone who reaches the server reads it without signing in |
| `protected` | `true` | `false`: `main` takes direct pushes |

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

### The organisation and its repositories

On the LAN, after the playbook made your account. Sign in to
`https://forgejo.<domain>` with it and make an access token under Settings,
Applications, with read and write access to organisations and
repositories. Put it in `forgejo_token`, then, from the repository's root:

```sh
tofu -chdir=terraform/stacks/git init
```

```sh
tofu -chdir=terraform/stacks/git apply
```

The organisation is public, which here means visible to anyone on the
LAN without signing in, and the account the token belongs to is its
only owner. An organisation that exists already cannot be taken over:
delete it in Forgejo first.

Each account gets its SSH keys, under the comment at the key's end, to
push and pull over SSH. The admin adds them, with the password Ansible
has. A key taken out of a list is taken off the account, and a key that
is on another account already is refused.

A repository is made empty. On a protected `main`:

* a change arrives through a pull request only, merged with a merge
  commit; you may merge your own;
* nobody pushes to it directly, force-pushes it or deletes it;
* the merged branch stays.

> [!IMPORTANT]
> A protected `main` refuses the first push into an empty repository too.
> Give a new repository `protected = false`, apply, push `main` before any
> other branch, then remove the line and apply again.

Removing a repository from the list archives it; its code stays on the
server.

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

`<owner>` is `sysadmin`, or an organisation made by hand on the mirror.
The first push makes the repository on
the mirror, and makes it public. A second push mirror, to GitHub, goes in
the same place.

### Open the mirror's own pages

Through a tunnel to Forgejo itself, past the rules for visitors:

```sh
ssh -J ubuntu@10.0.1.112 -L 3000:127.0.0.1:3000 ubuntu@10.250.112.111
```

Then open `http://localhost:3000`.
