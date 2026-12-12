"""Lists that are built from every machine in the inventory."""

from ansible.module_utils.parsing.convert_bool import boolean


def dns_records(hostvars, groups, domain, not_services):
    """Pi-hole records, `<address> <name> [<name> ...]`.

    Every machine gets `<machine>.<domain>`. Every group it is in, except
    the ones in `not_services`, is a service: `<group>.<domain>`, or
    `<machine>.<group>.<domain>` when the group has several machines. A
    service on a machine with an egress VM gets that VM's address.
    """
    records = []
    for host in _machines(groups):
        host_vars = hostvars[host]
        address = host_vars["ansible_host"]
        records.append(f"{address} {host}.{domain}")

        services = [
            group if len(groups[group]) == 1 else f"{host}.{group}"
            for group in host_vars["group_names"]
            if group not in not_services
        ]
        if not services:
            continue
        egress = host_vars.get("isolated_egress", "")
        reached = hostvars[egress]["ansible_host"] if egress in groups["all"] else address
        records.append(" ".join([reached] + [f"{name}.{domain}" for name in services]))
    return records


def monitored_machines(hostvars, groups, agent_port):
    """What Prometheus reads: one entry per machine that is not kept off.

    `vmid` is the number of a VM or container on its Proxmox host. A machine
    with an egress VM is read at that VM, on the ports it passes on. A
    Minecraft server there has two more pages, listed under `also`.
    """
    guests = groups["vms"] + groups.get("containers", [])
    machines = []
    for host in guests + groups["proxmox"] + groups.get("pis", []):
        host_vars = hostvars[host]
        spec = host_vars.get("pve_vm") or host_vars.get("pve_ct") or {}
        if not boolean(spec.get("running", True)):
            continue

        machine = {"name": host, "address": host_vars["ansible_host"], "port": agent_port}
        if host in guests:
            machine["vmid"] = host_vars["ansible_host"].split(".")[-1]

        egress = host_vars.get("isolated_egress", "")
        if egress:
            passed = hostvars[egress]["egress_monitoring_ports"]
            machine["address"] = hostvars[egress]["ansible_host"]
            machine["port"] = passed[agent_port]
            if host in groups.get("minecraft", []):
                machine["also"] = [
                    {"job": "minecraft", "port": passed[host_vars["minecraft_metrics_port"]]},
                    {
                        "job": "minecraft_stats",
                        "port": passed[host_vars["minecraft_stats_port"]],
                        # Many series that change slowly.
                        "interval": "15m",
                        "limit": 200000,
                    },
                ]
        machines.append(machine)
    return machines


def proxmox_apis(hostvars, groups):
    """The Proxmox hosts whose API the exporter reads, one entry per host.

    With a certificate for its name (role pve_webui) a host is asked by
    that name, and the certificate is checked. Without one it is asked by
    its address, unchecked.
    """
    apis = []
    for host in groups["proxmox"]:
        host_vars = hostvars[host]
        named = boolean(host_vars.get("caddy_https", False)) and host_vars.get("pve_webui_domain")
        apis.append(
            {
                "name": host,
                "address": host_vars["pve_webui_domain"] if named else host_vars["ansible_host"],
                "verify_tls": bool(named),
                "token_host": host,
            }
        )
    return apis


def _machines(groups):
    return (
        groups["proxmox"]
        + groups["vms"]
        + groups.get("containers", [])
        + groups.get("pis", [])
    )


class FilterModule:
    def filters(self):
        return {
            "dns_records": dns_records,
            "monitored_machines": monitored_machines,
            "proxmox_apis": proxmox_apis,
        }
