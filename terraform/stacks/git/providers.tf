# Read for this run only; never written to the state.
ephemeral "sops_file" "credentials" {
  source_file = "${path.root}/../../secrets/credentials.sops.yaml"
}

# The admin's password, which Ansible makes the admin with. Ansible's file
# is the only place it is kept.
ephemeral "sops_file" "forgejo" {
  source_file = "${path.root}/../../../ansible/inventory/group_vars/forgejo/secrets.sops.yaml"
}

# The domain and the SSH keys, which Ansible reads too. All of this file
# ends up in the state.
data "sops_file" "identity" {
  source_file = "${path.root}/../../../ansible/inventory/group_vars/all/identity.sops.yaml"
}

# The accounts, which Ansible makes, by handle. All of this file ends up in
# the state.
data "sops_file" "forgejo_names" {
  source_file = "${path.root}/../../../ansible/inventory/group_vars/forgejo/names.sops.yaml"
}

# The names of what is made here. All of this file ends up in the state.
data "sops_file" "names" {
  source_file = "${path.root}/../../secrets/names.sops.yaml"
}

locals {
  domain              = data.sops_file.identity.data["homelab_domain"]
  ssh_keys_authorized = yamldecode(data.sops_file.identity.raw).ssh_keys_authorized

  # Forgejo's name under the domain and its admin, as Ansible has them.
  forgejo        = yamldecode(file("${path.root}/../../../ansible/inventory/group_vars/forgejo/main.yml"))
  forgejo_domain = replace(local.forgejo.forgejo_domain, "{{ homelab_domain }}", local.domain)

  organisation = data.sops_file.names.data["forgejo_organisation"]
  accounts     = yamldecode(data.sops_file.forgejo_names.raw).forgejo_accounts
}

# Reached on the LAN only. The token is of a regular account, which owns
# what is made here.
provider "forgejo" {
  host      = "https://${local.forgejo_domain}"
  api_token = ephemeral.sops_file.credentials.data["forgejo_token"]
}

# The admin, for what Forgejo lets only an admin do.
provider "forgejo" {
  alias    = "admin"
  host     = "https://${local.forgejo_domain}"
  username = local.forgejo.forgejo_admin_user
  password = ephemeral.sops_file.forgejo.data["forgejo_admin_password"]
}
