# Where every Minecraft server keeps its backups (minecraft_backup_repository
# in Ansible), and where a new one loads its world from.
module "backups" {
  source = "../../modules/backup-bucket"
  # No name, no bucket. A bucket that exists is never removed by this: see
  # docs/cloud-resources.md.
  count = var.backup_bucket != "" ? 1 : 0

  name = var.backup_bucket
}
