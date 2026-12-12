# Minecraft: the tunnel

Three ways to let players reach [the server](minecraft.md) without
showing the home address. Each end makes its own key pair and never gives
away the private half.

| Way in | Who runs the public end |
|---|---|
| [Our own relay](#our-own-relay) | you, on a rented server from this repository |
| [Somebody else's relay](#somebody-elses-relay) | another person, with a clone of this repository |
| [NetBird](#netbird) | another person's NetBird network, as a second way in |

> [!NOTE]
> The server at home is installed through the tunnel, so every play skips
> it until the tunnel is up.

## Our own relay

Both ends are in this repository and read each other's public key. From
the repository's root, with the SOPS key unlocked
([secrets](../secrets.md)):

1. In `terraform/stacks/minecraft/terraform.tfvars`, set
   `relay_server = true`, then rent the relay:

   ```sh
   tofu -chdir=terraform/stacks/minecraft apply
   ```

2. A relay made anew has a new SSH host key; forget the old one:

   ```sh
   ssh-keygen -R ddg-craft.<domain>
   ```

3. Set up the relay, the egress VM and the server, from `ansible/`:

   ```sh
   ansible-playbook playbooks/site.yml --limit srv1,minecraft-server1-relay,minecraft-server1-egress,minecraft-server1
   ```

Players connect to `ddg-craft.<domain>`.

## Somebody else's relay

Two people, each with a clone of this repository and an inventory of
their own. Only public keys are exchanged.

> [!IMPORTANT]
> The relay's operator sees the home's public address. Players never do.

First agree on the tunnel's addresses and ports, for example:

| Setting | Value |
|---|---|
| relay's address in the tunnel | `10.99.226.1/24` |
| home end's address in the tunnel | `10.99.226.2` |
| ports passed on to players | `25565` TCP (Java), `19132` TCP and UDP (Bedrock) |
| the map's name | points at the relay, which serves it over HTTPS |

### 1. Home end: make a key

In `host_vars/minecraft-server1-egress/main.yml`, remove `egress_relay`,
`egress_vpn_address` and `egress_vpn_endpoint`, and run:

```sh
ansible-playbook playbooks/site.yml --limit srv1,minecraft-server1-egress
```

It shows the egress VM's public key. Send it to the relay's operator.

### 2. Relay: set up

Any Ubuntu server with a public address, in place of
minecraft-server1-relay in the `relay` group of `inventory/hosts.yml`,
with in its host_vars:

```yaml
relay_address: 10.99.226.1/24
relay_port: 51820
relay_peer_public_key: <public key from step 1>
relay_peer_address: 10.99.226.2
relay_forwards:
  - proto: tcp
    port: 25565  # Minecraft Java players
  - proto: tcp
    port: 19132  # Minecraft Bedrock players, joining (NetherNet)
  - proto: udp
    port: 19132  # Minecraft Bedrock players
relay_sites:
  - <the map's name>
```

Its provider's firewall lets in `51820` UDP, the two game ports, and `80`
and `443` TCP from everyone, and `22` TCP for whoever runs Ansible. Then:

```sh
ansible-playbook playbooks/site.yml --limit relay
```

It shows the relay's public key. Send it to the home end's operator, with
the relay's public address or name and the port, `51820`.

### 3. Home end: connect

In `host_vars/minecraft-server1-egress/main.yml`:

```yaml
egress_vpn_address: 10.99.226.2/32
egress_vpn_peer_public_key: <public key from step 2>
egress_vpn_endpoint: <relay's address or name>:51820
```

```sh
ansible-playbook playbooks/site.yml --limit srv1,minecraft-server1-egress,minecraft-server1
```

Players connect to the relay's address or name.

### What is sent

| Sent | From | To | Goes in |
|---|---|---|---|
| egress VM's public key | home end | relay | `relay_peer_public_key` |
| relay's public key | relay | home end | `egress_vpn_peer_public_key` |
| relay's address or name, and port | relay | home end | `egress_vpn_endpoint` |

## NetBird

Somebody else's NetBird network, in which a public server of theirs passes
the game ports to the egress VM. Players use that server's address. This
way in and the relay each work without the other.

> [!IMPORTANT]
> The operator of the NetBird network sees the home's public address.
> Players never do.

1. Ask the operator for the management server's address and a setup key,
   and write them as `egress_netbird_management_url` and
   `egress_netbird_setup_key` ([secrets](../secrets.md)):

   ```sh
   sops edit ansible/inventory/host_vars/minecraft-server1-egress/secrets.sops.yaml
   ```

2. Set up the egress VM, from `ansible/`:

   ```sh
   ansible-playbook playbooks/site.yml --limit minecraft-server1-egress
   ```

3. Read the egress VM's address in the network, and send it to the
   operator:

   ```sh
   ssh ubuntu@10.0.1.171 sudo netbird status
   ```

4. The operator's server passes `25565` TCP and `19132` TCP and UDP to that
   address, and masquerades them, so the replies return to it.

5. For the map, the operator's server serves a name of their choice over
   HTTPS and passes the requests to port `80` of that address.

6. Write the name players connect to, that server's, as
   `minecraft_public_name`, and set up minecraft-server1 again:

   ```sh
   sops edit ansible/inventory/host_vars/minecraft-server1/secrets.sops.yaml
   ```

> [!WARNING]
> Bedrock players cannot join while `minecraft_public_name` does not
> resolve.

### Switches

In `host_vars/minecraft-server1-egress/main.yml`:

| Setting | `false` means |
|---|---|
| `egress_vpn` | no tunnel to our relay; NetBird is the only way in |
| `egress_netbird` | no NetBird; it is removed from the egress VM |
| `egress_outbound_lan` | the server has no way out while the relay is gone, so Java logins fail |

With `egress_outbound_lan`, the server reaches Mojang through the home
connection while the relay is off or silent.
