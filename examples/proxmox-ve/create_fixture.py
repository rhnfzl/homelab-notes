import argparse
import json
import os
import re
import shlex
import socket
import subprocess
import sys


ROOTFS_GIB = 4
ID_PATTERN = r"[A-Za-z0-9][A-Za-z0-9_.-]{0,62}"
TEMPLATE_PATTERN = (
    rf"({ID_PATTERN}):vztmpl/[A-Za-z0-9][A-Za-z0-9_.-]*\.tar(\.(gz|xz|zst))?"
)


def lookup(path, *filters):
    try:
        result = subprocess.run(
            ["pvesh", "get", path, *filters, "--output-format", "json"],
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
        )
        return json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        raise ValueError(f"The Proxmox check failed at {path}.") from None


def preflight(args, node, template_storage):
    stores = lookup(f"/nodes/{node}/storage", "--content", "rootdir", "--enabled", "1")
    selected = next(
        (store for store in stores if store.get("storage") == args.storage), {}
    )
    if selected.get("active") not in (1, "1") or selected.get("shared") not in (0, "0"):
        raise ValueError(
            "Choose an active, non-shared storage that supports container root disks."
        )
    if int(selected.get("avail") or 0) < ROOTFS_GIB * 1024**3:
        raise ValueError(
            f"The selected storage reports less than {ROOTFS_GIB} GiB free."
        )

    templates = lookup(
        f"/nodes/{node}/storage/{template_storage}/content", "--content", "vztmpl"
    )
    if not any(template.get("volid") == args.template for template in templates):
        raise ValueError("The selected container template is missing from its storage.")

    # Check the ID immediately before creation. Proxmox also rejects an occupied ID.
    available = lookup("/cluster/nextid", "--vmid", str(args.id))
    if str(available) != str(args.id):
        raise ValueError("Proxmox did not confirm the requested guest ID is available.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Preview or create a stopped, isolated LXC fixture."
    )
    parser.add_argument("--id", type=int, required=True, help="unused Proxmox guest ID")
    parser.add_argument(
        "--storage", required=True, help="non-shared scratch storage for the root disk"
    )
    parser.add_argument(
        "--template", required=True, help="existing container template volume ID"
    )
    parser.add_argument(
        "--apply", action="store_true", help="create the selected guest"
    )
    args = parser.parse_args(argv)

    if not 100 <= args.id <= 999999999:
        parser.error("guest ID must be between 100 and 999999999")
    node = socket.gethostname().split(".")[0]
    if not re.fullmatch(ID_PATTERN, args.storage) or not re.fullmatch(ID_PATTERN, node):
        parser.error(
            "the node and storage identifiers must use letters, numbers, dots, hyphens, or underscores"
        )
    template = re.fullmatch(TEMPLATE_PATTERN, args.template)
    if template is None:
        parser.error(
            "template must be a cached container archive such as store:vztmpl/example.tar.zst"
        )
    if os.geteuid() != 0:
        parser.error("run on the disposable Proxmox VE node as root")

    command = [
        "pct",
        "create",
        str(args.id),
        args.template,
        "--rootfs",
        f"{args.storage}:{ROOTFS_GIB}",
        "--hostname",
        "proxmox-fixture",
        "--tags",
        "homelab-fixture",
        "--cores",
        "1",
        "--memory",
        "512",
        "--swap",
        "0",
        "--unprivileged",
        "1",
        "--onboot",
        "0",
        "--start",
        "0",
        "--force",
        "0",
    ]
    try:
        preflight(args, node, template.group(1))
        print(shlex.join(command), flush=True)
        if args.apply:
            subprocess.run(command, check=True)
        else:
            print("Preview only. The test container was not created.")
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
