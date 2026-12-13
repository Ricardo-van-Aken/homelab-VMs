# Settings; nothing secret. The secrets are encrypted *.sops.yaml files, and
# what Ansible needs as well is in ansible/inventory/group_vars.

repositories = {
  homeserver = {
    description = "The home server's machines and services, as code."
    private     = false
    # TODO: remove after the first push of main, and apply again.
    protected = false
  }
}
