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
| `forgejo/names.sops.yaml` | `forgejo_accounts` | the regular accounts, each under a handle you choose. No credentials: OpenTofu reads this file |
| `forgejo/secrets.sops.yaml` | `forgejo_account_secrets` | each account's `email` and `password`, under the same handle |
| `mirror/secrets.sops.yaml` | `forgejo_admin_email`, `forgejo_admin_password` | the admin of git-mirror, which also receives what is pushed |
| `all/secrets.sops.yaml` | `homelab_monitoring_tokens` | add a token for `git-mirror` and for `git-mirror-egress` |

An account in `forgejo_accounts`:

| Key | Default | Is |
|---|---|---|
| `name` | | the account's name |
| `ssh_keys_authorized` | `false` | `true`: it gets the keys in `ssh_keys_authorized`. One account only |
| `ssh_keys` | none | its other public keys, each with a comment at its end |

The stack `terraform/stacks/git` makes the organisation, its repositories
and the accounts' SSH keys. Under `terraform/secrets/`:

| File | Variable | Is |
|---|---|---|
| `names.sops.yaml` | `forgejo_organisation` | the organisation's name, which no account has |
| `credentials.sops.yaml` | `forgejo_token` | an access token of your account, the organisation's owner |

A repository in `repositories`, in the stack's `terraform.tfvars`:

| Key | Default | Is |
|---|---|---|
| `description` | empty | the line under its name |
| `private` | `true` | `false`: read without signing in |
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

On the LAN, from the repository's root. Make the token of your account
and store it in `forgejo_token`:

```sh
sops set terraform/secrets/credentials.sops.yaml '["forgejo_token"]' "\"$(ssh root@10.0.1.110 docker exec --user git forgejo forgejo admin user generate-access-token --username <account> --token-name opentofu --scopes write:organization,write:repository --raw)\""
```

```sh
tofu -chdir=terraform/stacks/git init
```

```sh
tofu -chdir=terraform/stacks/git apply
```

| Made | Is |
|---|---|
| the organisation | public, owned by your account. One that exists already is not taken over: delete it first |
| a repository | empty. Taking it out of the list archives it |
| a protected `main` | changed by pull request only, with a merge commit. No direct push, force-push or deletion |
| an SSH key | listed under the comment at its end. Taken out of its list, it leaves the account |

> [!IMPORTANT]
> A protected `main` refuses the first push too. Give a new repository
> `protected = false`, apply, push `main` first, then remove the line and
> apply again.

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
