# Minecraft: the standby

minecraft-server1-standby is [the same server](minecraft.md), rented, for
when the one at home is down. Both back up to one bucket, and a server
that has no world yet loads the newest backup from it, with the whitelist
and the mods' settings.

> [!CAUTION]
> Play on only one of the two at a time. Each would carry on with its own
> copy of the world.

## Move play to the standby

From the repository's root, with the SOPS key unlocked
([secrets](../secrets.md)):

1. If minecraft-server1 still runs, take a last backup there and stop it:

   ```sh
   ssh -J ubuntu@10.0.1.171 ubuntu@10.250.171.170 sudo docker exec minecraft-backup backup now
   ```

   ```sh
   ssh -J ubuntu@10.0.1.171 ubuntu@10.250.171.170 sudo docker compose --project-directory /opt/stacks/minecraft stop
   ```

2. In `terraform/stacks/minecraft/terraform.tfvars`, set
   `standby_server = true`, then rent the server:

   ```sh
   tofu -chdir=terraform/stacks/minecraft apply
   ```

3. A server made anew has a new SSH host key; forget the old one:

   ```sh
   ssh-keygen -R ddg-craft-standby.<domain>
   ```

4. Set it up, from `ansible/`. It loads the newest backup, which is up to
   15 minutes old:

   ```sh
   ansible-playbook playbooks/site.yml --limit minecraft-server1-standby
   ```

   Or, for a new world with an empty whitelist instead of the backup:

   ```sh
   ansible-playbook playbooks/site.yml --limit minecraft-server1-standby -e minecraft_backup_load_new_server=false
   ```

Players connect to `ddg-craft-standby.<domain>`. The map is at
`https://ddg-craft-standby.<domain>` and is drawn anew.

> [!WARNING]
> A standby you kept from last time still has its old world. Run
> `minecraft-restore latest with-settings` on it right after it starts:
> 15 minutes later it makes its first backup, and the old world would then
> be the newest one.

## Go back home

1. On the standby, take a last backup and stop the server:

   ```sh
   ssh root@ddg-craft-standby.<domain> docker exec minecraft-backup backup now
   ```

   ```sh
   ssh root@ddg-craft-standby.<domain> docker compose --project-directory /opt/stacks/minecraft stop
   ```

2. On minecraft-server1, load it:

   ```sh
   sudo minecraft-restore latest with-settings
   ```

3. Set `standby_server = false` and apply the stack.

> [!TIP]
> The standby costs money while it exists, and one that is made anew
> always starts from the newest backup. So remove it once you are back
> home.
