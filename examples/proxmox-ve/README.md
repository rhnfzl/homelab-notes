# Create a disposable Proxmox VE container

Create one stopped Linux container with a small root disk. Use it to check a template and guest settings before you attach networking or deploy an application.

## Choose an explicit target

Use a disposable Proxmox VE 9 node with Python 3.11 or newer and a cached container template. Run these commands from this directory on that node as root. Choose an unused guest ID and a local scratch storage with at least 4 GiB available.

See which storage pools can hold container root disks, then list the cached templates in your template storage. Substitute your test storage in the second command.

```sh
pvesm status --content rootdir
pvesm list example-templates --content vztmpl
```

## Preview the creation command

Replace these synthetic values with the selected targets on your disposable host.

```sh
fixture_id=9000
fixture_storage=example-scratch
fixture_template='example-templates:vztmpl/example-linux.tar.zst'
python3 create_fixture.py --id "$fixture_id" --storage "$fixture_storage" \
  --template "$fixture_template"
```

The script queries the node for the exact template and checks that the selected storage is active and marked as non-shared. It asks Proxmox whether the guest ID is free. Preview stops after printing the command. Review the guest ID, template, and storage before applying.

## Create and inspect the guest

```sh
python3 create_fixture.py --id "$fixture_id" --storage "$fixture_storage" \
  --template "$fixture_template" --apply
pct status "$fixture_id"
pct config "$fixture_id"
```

Expect `status: stopped`, the `homelab-fixture` tag, and an unprivileged container. The configuration requests one core, 512 MiB of memory, no swap, and a 4 GiB root disk. It creates no virtual network interface or additional mount. Start at boot is disabled. Proxmox rejects an occupied ID if another task has used it since preview.

To check the template, start this guest from the host and read its operating system details through `pct exec`. Shut down the guest when finished.

```sh
pct start "$fixture_id"
pct exec "$fixture_id" -- cat /etc/os-release
pct shutdown "$fixture_id"
```

## Clean up

In the web UI, select the guest that matches the ID and `homelab-fixture` tag. Confirm that its only disk is the scratch disk created by the example. Remove the disposable guest there when you no longer need it.

## What I checked

The unit tests use synthetic Proxmox responses. They check the read-only preview, the exact creation options, and refusal when storage is unsuitable, the template is missing, the guest ID is occupied, or the archive path is invalid. Run `python3 -B -m unittest -q` from this directory. I reviewed the commands against the Proxmox manuals. Creating, starting, and removing a guest still require a disposable Proxmox node for runtime verification. [Container commands](https://pve.proxmox.com/pve-docs/pct.1.html) · [Storage commands](https://pve.proxmox.com/pve-docs/pvesm.1.html) · [API shell](https://pve.proxmox.com/pve-docs/pvesh.1.html).

Use the [Terraform exercise](../infrastructure-as-code/README.md#check-a-guest-plan-without-proxmox) to check the same guest settings without a Proxmox node.
