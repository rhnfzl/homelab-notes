# Check a service and rehearse its recovery

I use separate tools to test whether a service answers, inspect the guest it runs in, and read logs from the failure window. Start with one harmless request and record its time. Check the relevant layer before restarting anything.

## Proxmox and Portainer

Proxmox manages virtual machines and Linux containers. Portainer manages Docker workloads. When one app fails, check its guest in Proxmox, then inspect the container state, recent logs, and mounts in Portainer. If several apps on the guest fail, check guest storage and network reachability before changing their stacks. [Proxmox documentation](https://github.com/proxmox/pve-docs) and [Portainer](https://github.com/portainer/portainer).

For a recoverability check, confirm which volumes and mounts carry state. Back up the app data separately. [Rehearse a guest restore](../backups.md#rehearse-a-guest-restore) in an isolated network, then check the app and its stored data.

## Check Proxmox storage headroom

Check the storage layer that produced the warning before changing disk allocations. A logical volume manager (LVM) thin pool shares physical space across guest disks. It stores allocation records in a separate metadata area.

| Reading | Where to check | What it tells me |
| --- | --- | --- |
| Guest filesystem usage | `df -h` inside the affected guest | Whether the filesystem has room for its own writes. |
| Thin-pool data usage | Pool `data_percent` on the host | How much of the pool's allocated data space is in use. |
| Thin-pool metadata usage | Pool `metadata_percent` on the host | How much space remains for allocation records and snapshots. |
| Expansion reserve | Volume group `vg_free` on the host | How much unallocated capacity LVM can use to grow the pool. |

On an LVM host, these inventory commands read state. Run them with an account allowed to inspect LVM.

```sh
lvs --units g -o vg_name,lv_name,lv_size,data_percent,metadata_percent,seg_monitor,lv_profile
vgs --units g -o vg_name,vg_size,vg_free
```

Check which profile applies and whether the pool is monitored. Compare the configured expansion step with the reserve. For example, a 5% data-space increment on a 400 GiB pool needs about 20 GiB before extent rounding and any metadata growth. A 12 GiB reserve cannot fund that full step. Expanding the pool leaves the guest's filesystem size unchanged.

If backups or trim coincide with slow services, compare I/O pressure and disk latency for the same time window. Check the source timestamp before interpreting a graph. The [synthetic metrics exercise](../../examples/storage-metrics/README.md) demonstrates this timestamp check.

## Semaphore UI

Semaphore UI runs automation jobs against selected targets. Before changing infrastructure, I check a job's repository revision, inventory, and inputs. For a rehearsal, use a test template that reads an OS fact from a disposable guest and exits. Check that the job logs show the expected target and stop if the inventory points anywhere else. Keep credentials and live inventories outside the example. [Semaphore UI](https://github.com/semaphoreui/semaphore).

## n8n

n8n connects application events to follow-up actions. Inspect the input, run status, and output of a failed workflow before replaying it. A run may have posted a message or written a record before a later step failed. Disable those side effects in a copy of the workflow and replay one synthetic event. The [n8n CLI exercise](../../examples/workflow/README.md) runs a fixture inside the container. [n8n](https://github.com/n8n-io/n8n).

## Uptime Kuma

Uptime Kuma monitors a service from the monitor's own network. Pick a path that represents what a reader or automation needs. A TCP check shows whether a port answers. An HTTP check can validate an application response. [Uptime Kuma](https://github.com/louislam/uptime-kuma).

Use the [uptime monitor example](../../examples/uptime-monitor/README.md) to take a fixture offline. Confirm the monitor sees both the failure and the recovery.

## Beszel and Glances

Beszel collects system metrics from agents. I use its history to check whether disk, memory, or CPU changed before a failure. Check the agent's last report before interpreting a flat graph. Glances gives me a live view of a host or guest while I reproduce the problem. Compare the same host and time window across the tools. [Beszel](https://github.com/henrygd/beszel) and [Glances](https://github.com/nicolargo/glances).

The [Beszel example](../../examples/beszel/README.md) pairs an isolated agent and checks for a sample. For a longer drill, stop the monitoring agent on a disposable guest. Confirm the metrics stop arriving while a separate HTTP check still passes. Start the agent and check that new samples appear.

## Loki and Grafana

Loki stores logs, and Grafana provides a place to query them. If a query is empty, check the collector, labels, and time range before changing the service. Use [the Alloy and Loki example](../../examples/observability/README.md) to trace a synthetic log entry. [Grafana Loki](https://github.com/grafana/loki).

Keep test labels limited to fixed roles. Request paths, message bodies, and account identifiers can expose private data if they appear in logs or panel exports.

An endpoint can answer while a scheduled workflow stops producing events. For a drill, send one synthetic completion event and check that it appears in Loki. Leave the endpoint up and pause the fixture workflow. Once the expected event window passes, confirm the query finds no recent completion. Check the scheduler and workflow before restarting the endpoint.

## PostgreSQL

Several apps share database infrastructure in the lab. For recovery, identify each app database and the roles it needs. Restore an app's test dump into a separate database, with any extensions it requires. Connect using its least-privileged role and confirm it can read its own fixture rows. The [energy dashboard example](../../examples/energy-dashboard/README.md) shows a separate read-only role for Grafana.

### pgAdmin 4

I use pgAdmin to check database objects and query results. Connect to a disposable database with a read-only account. In Query Tool, run a `SELECT` against a fixture table. Check the database name and expected row count before using the result to diagnose an application.

## Forgejo

Forgejo hosts Git repositories and the application data around them. For a rehearsal, create a throwaway repository and a single issue. After an isolated restore, clone the repo and open the issue. Check attachments or large files as well if you include them in your backup. [Forgejo source](https://codeberg.org/forgejo/forgejo).

## LiteLLM

LiteLLM gives clients one API for model providers. For a rehearsed change, configure a test alias and send a synthetic prompt to an isolated fixture or approved test provider. Check that the response comes from the expected alias. Send a request for an invalid alias and check the error before moving clients across. Keep provider credentials and request bodies out of example files and logs. [LiteLLM](https://github.com/berriai/litellm).

The [LiteLLM example](../../examples/litellm/README.md) checks both request paths in a container with no network access.

These checks describe how I isolate failures. The linked examples have their own verification notes. I have not run production restore or outage drills for this guide.
