# Secrets

Every secret is in a file ending in `.sops.yaml` or `.sops.json`, encrypted
with [SOPS](https://github.com/getsops/sops). Ansible decrypts them on its
own, and OpenTofu ([cloud resources](cloud-resources.md)) reads the same
files.

> [!IMPORTANT]
> The ones in the repository are encrypted for my key: you cannot read
> them, so delete them and make your own.

## Make a key

Install SOPS and [age](https://github.com/FiloSottile/age), then make a
key, protected with a passphrase you choose:

```sh
mkdir -p ~/.config/sops/age
```

```sh
age-keygen | age -p -o ~/.config/sops/age/key.age
```

It prints the key's public half. Put that in `.sops.yaml` in the
repository's root.

In every terminal you work in, unlock the key once. It asks for the
passphrase and keeps the key in memory only:

```sh
export SOPS_AGE_KEY=$(age -d ~/.config/sops/age/key.age | grep AGE-SECRET-KEY)
```

> [!TIP]
> A run that says it failed to get the data key means the key is not
> unlocked in that terminal.

## Write the files

The command opens an editor and encrypts on saving. Replace what it shows
with the names below and your values:

```sh
sops edit ansible/inventory/group_vars/all/identity.sops.yaml
```

The `main.yml` next to each file says what every value is, under a
`# SECRET:` line.

| File, under `ansible/inventory/` | Holds |
|---|---|
| `group_vars/all/identity.sops.yaml` | `homelab_domain`, `homelab_public_address`, `ssh_keys_authorized`. Nothing else, and nowhere else: they say whose homelab this is |
| `group_vars/all/secrets.sops.yaml` | `caddy_acme_email`, `caddy_dns_token`, `homelab_monitoring_tokens` |
| `group_vars/pihole/secrets.sops.yaml` | `pihole_web_password` |
| `group_vars/wireguard/secrets.sops.yaml` | `wireguard_admin_password` |
| `group_vars/forgejo/names.sops.yaml` | `forgejo_accounts`. OpenTofu writes it to its state, so no credential goes in this file |
| `group_vars/forgejo/secrets.sops.yaml` | `forgejo_admin_email`, `forgejo_admin_password`, `forgejo_account_secrets` |
| `group_vars/mirror/secrets.sops.yaml` | `forgejo_admin_email`, `forgejo_admin_password`, of the public mirror |
| `group_vars/jellyfin/secrets.sops.yaml` | `jellyfin_admin_password`, `jellyfin_users` |
| `group_vars/samba/secrets.sops.yaml` | `samba_password` |
| `group_vars/grafana/secrets.sops.yaml` | `grafana_admin_password` |
| `group_vars/mealie/secrets.sops.yaml` | `mealie_proxy_secret`, `mealie_admin_password` |
| `group_vars/minecraft/secrets.sops.yaml` | `minecraft_backup_access_key_id`, `minecraft_backup_secret_access_key`, `minecraft_backup_password` |
| `host_vars/torrent-egress/secrets.sops.yaml` | `egress_vpn_private_key`, when the VPN provider made the key pair |
| `host_vars/minecraft-server1/secrets.sops.yaml` | `minecraft_public_name`, the name players connect to |
| `host_vars/minecraft-server1-egress/secrets.sops.yaml` | `egress_netbird_management_url`, `egress_netbird_setup_key`, from the NetBird network's operator |

Only OpenTofu needs the files in `terraform/secrets/`; the `.example.yaml`
beside each shows what goes in.

| File, under `terraform/secrets/` | Holds |
|---|---|
| `credentials.sops.yaml` | `hcloud_token`, `forgejo_token`: what OpenTofu logs in with. It never writes them down |
| `names.sops.yaml` | `forgejo_organisation`. OpenTofu writes it to its state, so no credential goes in this file |

## Optional: an SSH key kept in the repository

If you don't have an SSH key for your homelab yet, make one and put its public
key (`~/.ssh/homelab_ed25519.pub`) in `ssh_keys_authorized`:

```sh
ssh-keygen -t ed25519 -C "homelab" -f ~/.ssh/homelab_ed25519
```

```sh
ssh-add ~/.ssh/homelab_ed25519
```

`ansible/homelab_ed25519.sops.json` is my own SSH private key, encrypted with
SOPS so I can share it between my computers. You cannot decrypt it,
and Ansible never reads it, so delete it. To share yours between your own
computers the same way, encrypt it, from `ansible/`:

```sh
sops encrypt --input-type binary --output-type json --output homelab_ed25519.sops.json ~/.ssh/homelab_ed25519
```

On another computer, restore it with:

```sh
(umask 077; sops decrypt --output-type binary --output ~/.ssh/homelab_ed25519 homelab_ed25519.sops.json)
```
