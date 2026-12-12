# Tunnels

An isolated VM reaches the internet, and is reached from it, through a
WireGuard tunnel from its egress VM (role `egress`) to a public end: a
rented server of ours (role `relay`) or a VPN provider.

* Each end makes its own key pair (role `tunnel_key`). A private key never
  leaves its machine; only public keys are exchanged.
* Each end is set up from plain variables alone, so somebody else can run
  the other end: `egress_vpn_address`, `egress_vpn_peer_public_key` and
  `egress_vpn_endpoint` at home; `relay_address`, `relay_peer_public_key`,
  `relay_peer_address` and `relay_forwards` on the relay.
* Reading the other end's public key from the inventory (`egress_relay`,
  `relay_egress`) is a convenience on top, never a requirement.
* The public end hides the home address: players and visitors connect to
  it, and the isolated VM's traffic leaves under its address.
* Without a tunnel nothing is forwarded. `egress_outbound_lan: true` lets
  the isolated network out through the home connection instead; say in a
  comment why a machine has it.
* A second way in (`egress_netbird`) works without the first, and the
  first without it.
