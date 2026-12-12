# Cloud resources

What is rented outside the house is made with
[OpenTofu](https://opentofu.org/docs/intro/install/) 1.13.9,
under `terraform/`. It is split into stacks, one per purpose. Each stack
keeps its own record of what it made, so working on one cannot change
another.

| Stack | Makes |
|---|---|
| `stacks/dns` | the domain's Domain Name System (DNS) zone at Hetzner, taken over as it is, and the records kept by hand |
| `stacks/ssh-keys` | your public SSH keys at Hetzner, which it puts on a new server; a key can be there only once, so every stack that rents a server looks them up here |
| `stacks/minecraft` | the bucket for the Minecraft backups, and two servers, each with its firewall and its name under the domain: the relay and the standby ([Minecraft](minecraft.md)) |

## Before the first run

OpenTofu takes what it shares with Ansible from the Ansible inventory, so
nothing is kept twice: the domain and your home's public address, the S3
credentials, the SSH keys, and the servers' names and ports. Make the
secret files first ([secrets](secrets.md)).

In the [Hetzner console](https://console.hetzner.com), in the project that
holds the zone, make:

* S3 credentials (Security, S3 credentials), for
  `group_vars/minecraft/secrets.sops.yaml`;
* an Application Programming Interface (API) token with read and write
  access (Security, API tokens), the one secret only OpenTofu needs:

```sh
sops edit terraform/secrets/credentials.sops.yaml
```

OpenTofu logs in with the token and the S3 credentials and never writes
them down.

## Run a stack

From the repository's root, the `dns` stack first:

```sh
tofu -chdir=terraform/stacks/dns init
```

```sh
tofu -chdir=terraform/stacks/dns plan
```

Read the plan before going on: it must destroy nothing. Records that are
in no stack are left alone. A zone or record that exists already is taken
over, not created: add an `import` block for it, with the zone's name or
`<zone>/<record>/<type>` as its `id`, and remove the block after the apply.

```hcl
import {
  to = hcloud_zone.main
  id = nonsensitive(local.domain)
}
```

```sh
tofu -chdir=terraform/stacks/dns apply
```

The `ssh-keys` and `minecraft` stacks are run the same way, in that order. In its `terraform.tfvars`, set
`backup_bucket`, and `relay_server` and `standby_server` to say which of
the two servers exist; both at once is fine. It prints the
`backup_repository` to put in `minecraft_backup_repository`.

A server's firewall exists only while the server does. An empty
`backup_bucket` means no bucket. Apply the `ssh-keys` stack before a stack
that rents a server.

## Remove a bucket

OpenTofu never empties or removes a bucket, so this is done by hand, and
it destroys every backup in it:

1. Make OpenTofu forget the bucket; `tofu state list` shows its address:

   ```sh
   tofu -chdir=terraform/stacks/minecraft state rm 'module.backups[0].minio_s3_bucket.this'
   ```

2. Delete the bucket in the [Hetzner console](https://console.hetzner.com).
3. Set `backup_bucket = ""` in `terraform.tfvars`.

## Keep the state

Each stack keeps what it made in a `terraform.tfstate` file next to its
code, out of git. Keep those files, and keep them to yourself: without
one, OpenTofu no longer knows what is its own, and it holds your domain
and home address in plain text.

## Add something

For something new, a bucket for photo backups for example, add a stack
beside these. `modules/backup-bucket` is a bucket that OpenTofu can
never empty or remove.
