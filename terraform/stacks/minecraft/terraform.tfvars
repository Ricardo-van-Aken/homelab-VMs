# Settings; nothing secret. The secrets are encrypted *.sops.yaml files, and
# what Ansible needs as well is in ansible/inventory/group_vars.

location = "fsn1"
# No bucket while the server is off.
# TODO: pick a new name to run the server again; nobody else at Hetzner may
# have it.
backup_bucket = ""

# Which of the two servers exist. The relay is needed while the server at
# home is in use; the standby only while it is down.
relay_server   = false
standby_server = false
