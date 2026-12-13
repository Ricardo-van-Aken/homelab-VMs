# The SSH keys of each account, to push and pull with: the keys Ansible
# puts on every machine when the account asks for them
# (ssh_keys_authorized), and its own (ssh_keys). By the account's handle and
# the comment at the end of the key.
locals {
  account_keys = merge([
    for handle, account in local.accounts : {
      for key in concat(
        try(account.ssh_keys_authorized, false) ? local.ssh_keys_authorized : [],
        try(account.ssh_keys, []),
      ) :
      "${handle}/${try(split(" ", trimspace(key))[2], "")}" => {
        user  = account.name
        title = try(split(" ", trimspace(key))[2], "")
        # Without the comment, as Forgejo stores it.
        key = join(" ", slice(split(" ", trimspace(key)), 0, 2))
      }
    }
  ]...)
}

# Adding a key to an account is the admin's to do.
resource "forgejo_ssh_key" "account" {
  provider = forgejo.admin
  # By name: the names show up in the plan, the keys themselves stay hidden.
  for_each = toset(nonsensitive(keys(local.account_keys)))

  user  = local.account_keys[each.key].user
  title = local.account_keys[each.key].title
  key   = local.account_keys[each.key].key

  lifecycle {
    precondition {
      condition     = !endswith(each.key, "/")
      error_message = "Every SSH key needs a comment after the key itself; Forgejo lists it under that name."
    }
    precondition {
      condition = length([
        for account in values(nonsensitive(local.accounts)) : account
        if try(account.ssh_keys_authorized, false)
      ]) <= 1
      error_message = "Only one account in forgejo_accounts can have ssh_keys_authorized: Forgejo keeps a key on one account only."
    }
  }
}
