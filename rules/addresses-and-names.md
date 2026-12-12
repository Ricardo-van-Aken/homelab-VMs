# Addresses and names

## Machines

* A physical machine is named kind plus number: `srv1`, `pi1`. A VM or
  container is named after its purpose: `monitoring`, `forgejo-git`.
* A service is a group in `inventory/hosts.yml`; a machine joins every
  group whose service it runs.
* Addresses are fixed. The number Proxmox gives a VM or container is the
  last octet of its address: `arcade`, `10.0.1.160`, is VM 160. The roles
  derive it, so a machine needs only `ansible_host`.
* The dns VM is `10.0.1.100` and the Pi `10.0.1.101`. Every list of DNS
  servers has them in that order.

## Names

The Pi-holes build the names from the inventory, under `homelab_domain`.
Nothing else defines a name.

| Name | For |
|---|---|
| `<machine>.<domain>` | every machine |
| `<service>.<domain>` | a service on one machine, by its group name |
| `<machine>.<service>.<domain>` | a service on several machines |

* Every name points at one address.
* A service on an isolated machine points at its egress VM.
* A service's own name variable follows the same form:
  `forgejo_domain: "forgejo.{{ homelab_domain }}"`.
