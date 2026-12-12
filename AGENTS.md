# Instructions for AI agents

Guidance for automated changes to this repository. Humans are welcome to read
it, but the README is written for them.

| Directory | Holds | Run from it |
|---|---|---|
| `ansible/` | all Ansible | `ansible-*` and `molecule` commands |
| `terraform/` | OpenTofu stacks | `tofu`, never `terraform` |
| `docker/` | images, one directory per tool | built from the repository's root |
| `docs/` | guides, one per service in `docs/services/` | |
| `rules/` | the rules below | |

## Rules

- [Dependency pinning](rules/dependency-pinning.md): every external input
  is immutable; how to resolve and bump a pin
- [Secrets](rules/secrets.md): SOPS only, you have no key; where each
  secret goes
- [OpenTofu](rules/opentofu.md): one stack per purpose, values read from
  the Ansible inventory, credentials kept out of the state
- [Network isolation](rules/network-isolation.md): a public or untrusted
  service gets its own network and egress VM
- [Tunnels](rules/tunnels.md): WireGuard, a key pair per end, each end
  runnable without the other
- [Addresses and names](rules/addresses-and-names.md): how machines are
  named and numbered, and where DNS names come from
- [Comments and documentation](rules/documentation.md): what goes where,
  the structure of a service's guide, and the Markdown to use

## Replies

When you give the user commands to run, put each command in its own code
block, so it can be copied on its own. A single command that continues over
several lines stays in one block.
