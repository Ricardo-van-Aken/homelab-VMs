# The public keys Hetzner puts on a new server. A key can be at Hetzner only
# once, so they are made here, and a stack that rents a server looks them up
# by name (data "hcloud_ssh_key").

# The keys Ansible puts on every machine (ssh_keys_authorized), by the
# comment at the end of each. They log in as root on a new server.
locals {
  ssh_keys = {
    for key in local.ssh_keys_authorized :
    try(split(" ", trimspace(key))[2], "") => key
  }
}

resource "hcloud_ssh_key" "admin" {
  # By name: the names show up in the plan, the keys themselves stay hidden.
  for_each = toset(nonsensitive(keys(local.ssh_keys)))

  name       = each.key
  public_key = local.ssh_keys[each.key]

  lifecycle {
    precondition {
      condition     = each.key != ""
      error_message = "Every key in ssh_keys_authorized needs a comment after the key itself; Hetzner lists it under that name."
    }
  }
}
