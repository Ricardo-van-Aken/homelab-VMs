# Proxmox: machine settings

What a machine's `host_vars` file can hold, and the storage pools of
[the host](proxmox.md). The number Proxmox gives a machine is the last
part of its `ansible_host`: `10.0.1.160` is machine 160.

## A VM: `pve_vm`

For a host in the group `vms`. Only `cores` and `memory` are usually set.

| Key | Default | Is |
|---|---|---|
| `cores` | `2` | |
| `memory` | `2048` | MiB, the most the VM gets |
| `balloon` | the VM's setting is kept | MiB the VM keeps at least; Proxmox may take the rest back when the host is short of memory. Equal to `memory`: nothing is taken back. `0`: no balloon device |
| `affinity` | not set | the host cores it runs on: `performance` or `efficiency` on a hybrid CPU, or numbers such as `0-3,8`. Removing the key keeps the VM's setting |
| `bios` | `seabios` | or `ovmf`, which gets an EFI disk |
| `vga` | `serial0` | `none` when a passed-through GPU is the display |
| `nameservers` | `pve_vms_nameservers` | a list of DNS servers |
| `hostpci` | `[]` | PCI devices from `pve_passthrough_devices`, as `qm set --hostpciN` takes them: `0000:84:00,pcie=1,x-vga=1`. The VM gets fixed memory, without a balloon device |
| `shares` | `[]` | host datasets mounted with virtiofs: each has a `dataset` and the `path` the VM mounts it at |
| `disks` | `[]` | extra virtual disks, `scsi1` onwards: each has a `storage` and a `size` in GiB. Made once, never resized or removed |
| `networks` | one card on the LAN | network cards, see below |
| `firewall` | see below | the VM's firewall rules |
| `restart_on_change` | `true` | `false`: changed settings wait for the VM's next start, and the run lists them |
| `wait_for_ssh` | `true` | `false` for a VM the Proxmox host cannot reach |
| `running` | `true` | `false`: kept, but shut down and left out of every play |
| `onboot` | `true` | `false`: stays off when the host starts |
| `start_order` | not set | a number; lower starts first, before the VMs without one |
| `untrusted` | `false` | `true`: no balloon device, no guest agent, no USB tablet, and `shares` and `hostpci` are refused |
| `node` | the only host | the Proxmox host it runs on |

> [!NOTE]
> `balloon` equal to `memory` also makes the Proxmox web UI show what the
> guest really uses. Without a balloon device it shows the memory the host
> holds for the VM, which climbs to all of it.

A card in `networks`, the first one being `net0`:

| Key | Default | Is |
|---|---|---|
| `bridge` | `pve_vms_bridge` | |
| `address` | `ansible_host` on the first card | |
| `prefix` | `pve_vms_network_prefix` | |
| `gateway` | `pve_vms_gateway` on the first card, when it sets no `address` | |
| `forwards` | `false` | `true`: the VM routes other machines' traffic out of this card, so it may send from any address |

## A container: `pve_ct`

For a host in the group `containers`. Every container is unprivileged.

> [!WARNING]
> A container shares the host's kernel. Nothing untrusted or reached from
> the internet belongs in one: make that a VM.

| Key | Default | Is |
|---|---|---|
| `cores` | `1` | |
| `memory` | `512` | MiB |
| `swap` | `0` | MiB |
| `disk` | `8` | GiB of root disk. Set when the container is made, never resized |
| `docker` | `false` | `true`: Docker can run in it |
| `shares` | `[]` | host datasets as directories: each has a `dataset`, a `path` and, when wanted, an `owner` |
| `nameservers` | `pve_containers_nameservers` | a list of DNS servers |
| `firewall` | see below | the container's firewall rules |
| `running`, `onboot`, `start_order`, `node` | as for a VM | |

`owner` of a share is the user in the container that owns everything in
it. Give the dataset that number plus 100000 as its owner in
`pve_storage_pools`.

## Firewall rules: `firewall`

In `pve_vm` or `pve_ct`.

| Key | Default | Is |
|---|---|---|
| `in` | `[]` | what the machine serves, see below |
| `lan` | `dns` | what it may reach on the LAN: `dns`, `all` or `none` |
| `monitoring` | `false` | for a machine with `lan: none`: the monitoring VM may read its metrics, and it may send logs there |
| `monitoring_ports` | `[]` | more ports the monitoring VM may read |
| `out_only` | `[]` | when set, all other outgoing traffic is dropped: each has a `dest`, a `proto` and a `port` |

A rule in `in`:

| Key | Default | Is |
|---|---|---|
| `proto` | any | `tcp` or `udp`; required with a `port` |
| `port` | any | a port, or a range such as `47998:48000` |
| `from` | `lan` | `lan`, `any`, or an address or network |
| `iface` | every card | only on this card, such as `net1` |

Every port carries a comment on its line saying why it is open:

```yaml
firewall:
  in:
    - proto: tcp
      port: 443  # the web UI, through Caddy
```

## Storage pools: `pve_storage_pools`

In the Proxmox host's `host_vars`. A pool is made once, from empty disks,
and never made again or destroyed.

| Key | Is |
|---|---|
| `name` | the pool, such as `tank` |
| `layout` | `mirror`, `raidz`, `raidz2`, or `""` for a stripe |
| `disks` | ids from `/dev/disk/by-id`, never `sdX` |
| `properties` | ZFS properties of the pool's root dataset |
| `datasets` | see below |

A dataset:

| Key | Default | Is |
|---|---|---|
| `name` | | `movies` is `tank/movies`, mounted at `/tank/movies` |
| `properties` | `{}` | ZFS properties |
| `owner` | `root` | the user and group number that own it; VMs see the same number |
| `mode` | `"0755"` | |
| `share` | `true` | VMs can mount it with virtiofs |
| `storage`, `content` | not set | also a Proxmox storage under this name, for this content, such as `images,rootdir` for VM disks and container roots |
