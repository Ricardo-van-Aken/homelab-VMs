# Secrets

Never write a plaintext secret into the repository. Secrets are encrypted
with SOPS, and you have no key: name the file and the variable, and leave
writing it to the maintainer (`sops edit <file>`).

| Secret | File |
|---|---|
| of a group or host | `secrets.sops.yaml` in its directory under `ansible/inventory/group_vars/` or `host_vars/` |
| the domain, the home's public address and the SSH public keys | `group_vars/all/identity.sops.yaml`. OpenTofu writes all of it to its state, so no credential goes in it |
| a name Ansible and OpenTofu both need, which OpenTofu writes to its state | `names.sops.yaml` in the group's or host's directory, without credentials |
| a credential only OpenTofu needs | `terraform/secrets/credentials.sops.yaml` |
| a name only OpenTofu needs, which it writes to its state | `terraform/secrets/names.sops.yaml`, without credentials |

The keys of a file in `terraform/secrets/` are in the `.example.yaml`
beside it.

* A group or host gets a directory with its first secret: `<name>.yml`
  becomes `<name>/main.yml`.
* Comments in a SOPS file are encrypted too. So each key has an entry in
  the `main.yml` beside it, and a row in `docs/secrets.md`:

  ```yaml
  # Password for the admin UI.
  # SECRET: in secrets.sops.yaml.
  # pihole_web_password: <string>
  ```

* The domain and the home address appear nowhere else. In documentation
  and examples, write `<domain>` or `example.org`, and `203.0.113.7`.
* Tasks that handle a secret carry `no_log: true`.
