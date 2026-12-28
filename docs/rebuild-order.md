# Bring up the lab in dependency order

I rebuild one layer at a time. Each layer has a check that tells me when it is ready for the next one. Use disposable inputs if you only want to try a service.

If the host and local backup storage are both gone, start with the [offsite recovery checks](backups.md#recover-after-total-host-loss). For a [timed recovery drill](backups.md#time-a-recovery-drill), include the time needed to regain access.

| First bring up | Before moving on |
| --- | --- |
| [Proxmox and storage](hardware.md) | Verify management access and storage health. Confirm that a recovery copy is available away from the host. |
| [Network paths](runbooks/network-paths.md) | Resolve a test name from the intended zone. Check one allowed path and one denied path. |
| [Guest definitions and configuration](infrastructure-as-code.md) | Review the guest plan and storage changes. Apply configuration to one test target and run it again to check for unintended changes. |
| [Data stores and service state](backups.md) | Restore a small known record into isolated storage and read it using the intended application role. |
| [Applications and workflows](../catalogue/README.md) | Bring up dependencies first. Check one operation you rely on, such as finding a saved article or receiving a broker message. |
| [Monitoring and publishing](ci-and-website.md) | Check that an alert or log can reach its destination. Confirm that intended code and data revisions are visible after an authorized deploy. |

The [rebuild rehearsal](../examples/rebuild-rehearsal/README.md) tests the handoffs between guest setup, a workflow, PostgreSQL, and Restic. It restores synthetic records into an empty database and checks them through the rebuilt application.

Start with a [standalone example](../examples/README.md) to try one layer. The linked examples record their own checks.
