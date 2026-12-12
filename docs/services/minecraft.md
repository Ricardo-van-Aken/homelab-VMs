# Minecraft

[![Fabric](https://img.shields.io/badge/Fabric-modded-DBD0B4)](https://fabricmc.net)
[![Java and Bedrock](https://img.shields.io/badge/players-Java_and_Bedrock-62B47A)](https://geysermc.org)

A Fabric server for Java players, which Bedrock players can join too
(Geyser and Floodgate). Players connect to a rented relay, so the home
address shows up nowhere. The mods are listed in
`ansible/roles/services/minecraft/defaults/main.yml`.

> [!WARNING]
> The server is switched off. minecraft-server1, with its world, and its
> egress VM are kept, shut down. The rented servers and the backup bucket
> are gone, so there are no backups. To run it again:
> [switch it on](#switch-it-on-again).

```mermaid
flowchart LR
  players([players]) --> relay[minecraft-server1-relay<br>rented]
  relay <-->|WireGuard tunnel| egress[minecraft-server1-egress]
  subgraph isolated network
    server[minecraft-server1]
  end
  egress --> server
  server -->|backups| bucket[(bucket)]
  standby[minecraft-server1-standby<br>rented] -->|backups| bucket
```

## Machines

| Machine | Address | Is |
|---|---|---|
| minecraft-server1 | 10.250.171.170 | the server, a VM at home on an isolated network of its own |
| minecraft-server1-egress | 10.0.1.171 | that VM's only way in and out: the home end of the tunnel |
| minecraft-server1-relay | `ddg-craft.<domain>` | a rented server, the public end of the tunnel |
| minecraft-server1-standby | `ddg-craft-standby.<domain>` | the same server, rented, for when the one at home is down ([standby](minecraft-standby.md)) |

The two rented servers and the bucket are made by the `minecraft` stack of
[cloud resources](../cloud-resources.md).

## Settings

In `ansible/inventory/group_vars/minecraft/main.yml`:

| Variable | Set to |
|---|---|
| `minecraft_eula` | `true`, to agree to Mojang's [End User License Agreement (EULA)](https://aka.ms/MinecraftEULA) |
| `minecraft_seed`, `minecraft_world` | the seed, and the world's name. A seed only counts when a world is created: for another seed, give the world a new name |
| `minecraft_world_radius`, `minecraft_dimension_radius` | the border a new world starts with, and another one for the Nether or the End |
| `minecraft_config_files` | mod settings such as `structurify.json`, saved under `inventory/files/minecraft/`. A new world is created with them; after that the files on the server are kept |
| `minecraft_datapacks` | zip files under `inventory/files/minecraft/datapacks/`. Loaded at every start; one that is no longer listed is dropped |
| `minecraft_backup_repository`, `minecraft_backup_region` | the bucket, `s3:https://<endpoint>/<bucket>`, and its region |

In `secrets.sops.yaml` beside it ([secrets](../secrets.md)):

| Variable | Is |
|---|---|
| `minecraft_backup_access_key_id`, `minecraft_backup_secret_access_key` | a key pair that may read and write the bucket |
| `minecraft_backup_password` | a long random password that encrypts the backups |

> [!CAUTION]
> Keep `minecraft_backup_password` somewhere else too. Without it no backup
> can be read.

## Set up

1. Make the rented servers and the bucket
   ([cloud resources](../cloud-resources.md)).
2. Set up the tunnel, the egress VM and the server, from `ansible/`:

   ```sh
   ansible-playbook playbooks/site.yml --limit srv1,minecraft-server1-relay,minecraft-server1-egress,minecraft-server1
   ```

Other ways to build the tunnel, with a relay somebody else runs or over
NetBird: [the tunnel](minecraft-tunnel.md).

### Switch it on again

1. Remove `running: false` from `host_vars/minecraft-server1/main.yml`
   and `host_vars/minecraft-server1-egress/main.yml`.
2. Give `backup_bucket` a new name in
   `terraform/stacks/minecraft/terraform.tfvars`, apply the stack, and put
   the `backup_repository` it prints in `minecraft_backup_repository`.
3. Set up [the tunnel](minecraft-tunnel.md) again: the relay, or a new
   setup key for NetBird.
4. Run the playbook, from `ansible/`:

   ```sh
   ansible-playbook playbooks/site.yml
   ```

### On another rented machine

The role also runs on any Ubuntu machine with 10 GB of memory or more,
without a tunnel:

1. Add the machine to the `minecraft` group in `inventory/hosts.yml`, and
   only to that group.
2. Give it a `host_vars/<name>.yml` with `ansible_host` and `ansible_user`,
   and `minecraft_data_device` if the worlds go on a disk of their own.
3. For the map, set `minecraft_map_domain` to a name that points at the
   machine.
4. Run the playbook with `--limit <name>`.

> [!WARNING]
> Nothing in this repository firewalls that machine. In the provider's
> firewall, open `25565` TCP, `19132` TCP and UDP, and `80` and `443` TCP
> to everyone, and `22` TCP to your own address only.

## Addresses and ports

| Name | Opens |
|---|---|
| `ddg-craft.<domain>` | the server, for players |
| `https://map.ddg-craft.<domain>` | a map of the world (BlueMap), without a login |
| `ddg-craft-standby.<domain>` | the standby, for players and its map |

| Machine | Port | For |
|---|---|---|
| relay | 22/tcp | SSH, from home only |
| relay | 51820/udp | WireGuard, from minecraft-server1-egress |
| relay | 25565/tcp, 19132/tcp+udp | Minecraft, passed down the tunnel |
| relay | 80/tcp, 443/tcp | the map |
| egress | 22/tcp | SSH |
| egress | 9101-9103/tcp | the server's metrics, the game's figures and the players' statistics, for the monitoring VM only |
| server | 22/tcp | SSH, from the egress VM only |
| server | 25565/tcp | Java players |
| server | 19132/tcp+udp | Bedrock players (Geyser) |
| server | 80/tcp | the map; the relay adds HTTPS |

## Operating

Commands on a server go after one of these:

| Server | Put in front |
|---|---|
| minecraft-server1 | `ssh -J ubuntu@10.0.1.171 ubuntu@10.250.171.170 sudo` |
| minecraft-server1-standby | `ssh root@ddg-craft-standby.<domain>` |

| To | Command on the server |
|---|---|
| see who is online | `docker exec minecraft rcon-cli list` |
| run a game command | `docker exec minecraft rcon-cli "<command>"` |
| follow the log | `docker logs -f --tail 100 minecraft` |
| restart | `docker restart minecraft` |
| stop, or `start` | `docker compose --project-directory /opt/stacks/minecraft stop` |
| back up now | `docker exec minecraft-backup backup now` |
| list the backups | `minecraft-restore` |
| load a backup | `minecraft-restore <ID>`, or `latest` for the newest |
| load a backup with whitelist, operators, bans and mod settings | `minecraft-restore <ID> with-settings` |

### Game commands

Nobody gets in without being on the whitelist. That, and anything else on
the running server, is changed with commands, without Ansible. An operator
types them in the game with a `/` in front.

| Command | Does |
|---|---|
| `whitelist add <name>` | lets a Java player in |
| `fwhitelist add <gamertag>` | lets a Bedrock player in |
| `whitelist remove <name>` | removes a player; Bedrock names start with a `.` |
| `op <name>` | lets a player run these commands in the game |
| `worldborder set <width>` | moves the border of the Overworld; the width is twice the distance from the middle |
| `execute in minecraft:the_nether run worldborder set <width>` | the same for the Nether; `minecraft:the_end` for the End |
| `chunky radius 2500`, then `chunky start` | creates the Overworld up front, so nobody waits for it |
| `gamerule players_sleeping_percentage 66` | how many of the players have to sleep to skip the night, in percent |
| `ledger inspect` | hit a block to see who changed it; `ledger rollback` undoes changes |
| `spark profiler start`, then `spark profiler stop` | measures where the server's time goes, and gives a link to the result |

The mods' settings are files in `/srv/minecraft/data/config` on the VM;
restart the server after changing one.

### Backups

The world and the server's settings are backed up to a Simple Storage
Service (S3) bucket every 15 minutes while somebody is playing
(`minecraft_backup_interval`). Backups are encrypted before they leave the
machine, and only what changed is uploaded.

A restore stops the server, puts the world back and starts it again. The
world from before the restore is kept next to it until you delete it.

### Players who are refused after an update

| Players | Bump in the role's mod list |
|---|---|
| Bedrock, after their client updated on its own | `geyser` |
| Java, on a newer Minecraft than the server's | `viafabric` |

How to bump: [dependency pinning](../../rules/dependency-pinning.md).
