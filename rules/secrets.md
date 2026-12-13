# Secrets

Never write a plaintext secret into the repository. Secrets are encrypted
with SOPS, and you have no key: name the file and the variable, and leave
writing it to the maintainer (`sops edit <file>`).

| Secret | File |
|---|---|
| of a group or host | `secrets.sops.yaml` in its directory under `ansible/inventory/group_vars/` or `host_vars/` |
| the domain, the home's public address and the SSH public keys | `group_vars/all/identity.sops.yaml` |
| a name OpenTofu puts in a resource | `names.sops.yaml`: beside the group's `secrets.sops.yaml` when Ansible needs it too, otherwise in `terraform/secrets/` |
| a credential only OpenTofu needs | `terraform/secrets/credentials.sops.yaml` |

* OpenTofu writes `identity.sops.yaml` and every `names.sops.yaml` to its
  state: no credential goes in them.
* The keys of a file in `terraform/secrets/` are in the `.example.yaml`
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
