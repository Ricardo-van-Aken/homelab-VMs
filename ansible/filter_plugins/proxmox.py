"""Settings of a VM or container, as `qm set` and `pct set` take them.

Proxmox prints and takes settings as `key: value` strings. The filters here
turn a machine's `pve_vm` or `pve_ct` into those, and pick the ones that
differ from what Proxmox has.
"""

import re

from ansible.module_utils.parsing.convert_bool import boolean


def pve_config(lines):
    """The output of `qm config` or `pct config` as a dict."""
    config = {}
    for line in lines:
        key, _, value = line.partition(":")
        config[key] = value.removeprefix(" ")
    return config


def pve_vm_settings(spec, current, name, address, tag, bridge, gateway, prefix,
                    nameservers, core_sets):
    """Every setting role pve_vms owns on one VM.

    `spec` is the VM's pve_vm on top of the role's defaults, `current` its
    config now, `address` its ansible_host.
    """
    tags = [t for t in current.get("tags", "").split(";") if t] + [tag]
    onboot = boolean(spec["onboot"]) and boolean(spec["running"])
    wanted = {
        "name": name,
        # The role's tag, beside any tags the VM already has.
        "tags": ";".join(sorted(set(tags))),
        "cores": str(spec["cores"]),
        "memory": str(spec["memory"]),
        "bios": spec["bios"],
        "vga": spec["vga"],
        "onboot": str(int(onboot)),
    }
    if "start_order" in spec:
        wanted["startup"] = f"order={spec['start_order']}"

    for i, net in enumerate(spec.get("networks", [{}])):
        wanted.update(_vm_card(i, net, current, address, bridge, gateway, prefix))

    if nameservers:
        wanted["nameserver"] = " ".join(nameservers)
    if "balloon" in spec:
        wanted["balloon"] = str(spec["balloon"])
    if "affinity" in spec:
        # performance or efficiency, or core numbers as they are.
        wanted["affinity"] = core_sets.get(spec["affinity"], str(spec["affinity"]))
    # A passed-through device pins all of the VM's memory.
    if spec["hostpci"]:
        wanted["balloon"] = "0"
    if boolean(spec["untrusted"]):
        wanted.update({"balloon": "0", "agent": "0", "tablet": "0"})

    # Extra disks from scsi1 on. One that exists is left out, so its data
    # is never touched.
    for n, disk in enumerate(spec["disks"], start=1):
        if f"scsi{n}" not in current:
            wanted[f"scsi{n}"] = f"{disk['storage']}:{disk['size']},iothread=1,discard=on"
    for i, device in enumerate(spec["hostpci"]):
        wanted[f"hostpci{i}"] = device
    for i, share in enumerate(spec["shares"]):
        wanted[f"virtiofs{i}"] = f"dirid={share['dataset']}"
    return wanted


def _vm_card(i, net, current, address, bridge, gateway, prefix):
    """netN and ipconfigN of one network card.

    An existing card keeps its MAC address. The first card gets the VM's
    address and the gateway unless it names its own.
    """
    bridge = net.get("bridge", bridge)
    card = current.get(f"net{i}", "")
    if card:
        card = re.sub("bridge=[^,]*", f"bridge={bridge}", card)
        card = re.sub(",?firewall=[01]", "", card) + ",firewall=1"
    else:
        card = f"virtio,bridge={bridge},firewall=1"

    first = i == 0
    ip = net.get("address", address if first else "")
    gw = net.get("gateway", gateway if first and "address" not in net else "")
    ipconfig = f"ip={ip}/{net.get('prefix', prefix)}"
    if gw:
        ipconfig += f",gw={gw}"
    return {f"net{i}": card, f"ipconfig{i}": ipconfig}


def pve_vm_changes(wanted, current, tag):
    """The settings in `wanted` that differ from `current`."""
    changes = {}
    for key, value in wanted.items():
        now = current.get(key, "")
        if key.startswith("virtiofs"):
            # Proxmox may print its defaults after the mapping id.
            mapping = re.search("dirid=[^,]*", now)
            now = mapping.group(0) if mapping else ""
        if key == "tags" and tag in now.split(";"):
            # Proxmox orders the tags itself.
            continue
        if now != value:
            changes[key] = value
    return changes


def pve_ct_settings(spec, name, tag, nameservers, dataset_paths):
    """Every setting role pve_containers owns on one container, but its card.

    `spec` is the container's pve_ct on top of the role's defaults.
    """
    onboot = boolean(spec["onboot"]) and boolean(spec["running"])
    wanted = {
        "hostname": name,
        "tags": tag,
        "cores": str(spec["cores"]),
        "memory": str(spec["memory"]),
        "swap": str(spec["swap"]),
        "onboot": str(int(onboot)),
    }
    if boolean(spec["docker"]):
        wanted["features"] = "keyctl=1,nesting=1"
    if "start_order" in spec:
        wanted["startup"] = f"order={spec['start_order']}"
    if nameservers:
        wanted["nameserver"] = " ".join(nameservers)
    # Each dataset as a mount point: its directory on the host, and where
    # the container sees it.
    for i, share in enumerate(spec["shares"]):
        wanted[f"mp{i}"] = f"{dataset_paths[share['dataset']]},mp={share['path']}"
    return wanted


def pve_ct_changes(wanted, current, card):
    """The settings in `wanted` and of the card that differ from `current`.

    Proxmox orders the parts of a list itself, so `features`, `tags` and
    the card in `net0` are compared part by part.
    """
    changes = {}
    for key, value in wanted.items():
        now = current.get(key, "")
        if key == "features":
            same = sorted(now.split(",")) == sorted(value.split(","))
        elif key == "tags":
            # The role's tag, beside any tags the container already has.
            same = value in now.split(";")
            value = ";".join([t for t in now.split(";") if t] + [value])
        else:
            same = now == value
        if not same:
            changes[key] = value

    now = dict(part.split("=", 1) for part in current.get("net0", "").split(",") if "=" in part)
    if any(now.get(key, "") != value for key, value in card.items()):
        changes["net0"] = ",".join(f"{k}={v}" for k, v in {**now, **card}.items())
    return changes


class FilterModule:
    def filters(self):
        return {
            "pve_config": pve_config,
            "pve_vm_settings": pve_vm_settings,
            "pve_vm_changes": pve_vm_changes,
            "pve_ct_settings": pve_ct_settings,
            "pve_ct_changes": pve_ct_changes,
        }
