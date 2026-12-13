# OpenTofu

Run `tofu`, never `terraform`. The directory is still `terraform/`.

* One stack per purpose under `terraform/stacks/`, each with its own state
  and lock file. Name a stack after what it is for, never after a provider.
* A stack reads what another stack owns through a data source, not through
  its state.
* A value Ansible also has is read from the Ansible inventory by path,
  never copied. A `main.yml` read this way stays plain YAML, without tagged
  values such as `!unsafe`.
* Read credentials with `ephemeral "sops_file"`, so they stay out of the
  state. `data "sops_file"` writes the whole file into the state: use it
  only for a file that holds no credential: `identity.sops.yaml` or a
  `names.sops.yaml`.
* `terraform.tfvars` holds settings only and is committed. State files are
  never committed.
* There is no OpenTofu lint in CI yet: run `tofu fmt -check
  -recursive` and `tofu validate` in each stack.
