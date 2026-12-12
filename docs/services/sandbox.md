# Sandbox

A container with a test page, to try out containers on the Proxmox host.

## Machines

| Machine | Address | Runs |
|---|---|---|
| sandbox | 10.0.1.180 | a test page (whoami), in a container |

## Set up

From `ansible/`:

```sh
ansible-playbook playbooks/site.yml --limit sandbox
```

## Addresses and ports

The test page is at `https://whoami.<domain>`.

| Port | For |
|---|---|
| 22/tcp | SSH |
| 443/tcp | the test page |
