# Backups and restores

I back up application data and complete Proxmox guests. Application backups recover a database or configuration after a bad change. Guest backups help rebuild a virtual machine or container after a disk fails.

| Backup | What to include | Example schedule |
| --- | --- | --- |
| Service data | Application configuration, volumes, and a consistent database copy | Daily and before updates |
| Proxmox guest | Guest configuration and included disks or volumes in Proxmox Backup Server | Nightly |
| Offsite copy | Encrypted Restic snapshots in object storage for selected recovery files | Daily, with a monthly recovery drill |

These schedules and paths are examples. Check how much data you can lose and how long you can wait for a restore. A backup on the same disk shares that disk's failure risk. Keep a separate copy with access controls that survive loss of the host or an application account.

## Choose a recovery path

- Restore service data when an update or configuration change damages one application. For a database, use a consistent dump or the database's supported backup process.
- Restore a guest when its disk or operating system fails. Check that the guest backup includes the volumes you need.
- Use the [host-loss recovery path](#recover-after-total-host-loss) when both the host and its local backup storage are unavailable.

Check backup freshness, then open or restore a sample. A completed upload says that data was written. A recovery drill tells you whether the data and keys are enough to rebuild the service.

## Recover after total host loss

I use local guest backups for guest failures. When the host and its local backup storage are both gone, I rebuild from configuration and restore unique state from offsite copies.

My Proxmox Backup Server runs on the same physical host as the guests it protects. The offsite copies contain selected application data. They do not contain complete guest images. A second guest on the same host still depends on that host.

Before a drill, mark the failed machine and everything it stores as unavailable. Pick a recovery path using only the copies you can still reach.

| What survives | What you can recover |
| --- | --- |
| A verified guest backup on independent storage | Restore the guest on compatible hardware. Recover excluded mounts separately. |
| Configuration and offsite application data | Create fresh guests. Restore each application and its state in [dependency order](rebuild-order.md). |
| Configuration alone | Recreate the service. Record which data you cannot recover before allowing new writes. |

| Stage | Acceptance check |
| --- | --- |
| Recover access | From another machine, open the repository and obtain the backup credentials and encryption keys from independent storage. List and read a backup without the old host. |
| Build an isolated target | Recreate storage, networks, and guest definitions. Keep scheduled jobs and outbound actions disabled. Rebuild disposable guests, such as the CI runner, from their definitions. |
| Restore unique state | Recover native application state, databases, persistent volumes, and separate copies of omitted mounts. Restore workflow encryption keys before testing saved connections. |
| Prove the result | Check backup age and compare a known record or configuration item. Test one application operation, then record the recovery time and anything the backup left out. |
| Return to service | Review access and network settings before enabling traffic and writers. Bring up one dependency at a time. |

I have restored database and application state on an independent target in my lab. For a local exercise, the [workflow rebuild rehearsal](../examples/rebuild-rehearsal/README.md) starts with an empty replacement database and checks replay through the application. It covers application recovery with a synthetic backup stored on the test guest.

### Time a recovery drill

Start the clock at simulated failure. Include detection, access from another machine, storage preparation and service checks. Record the age of the newest usable backup separately.

1. Check that the replacement has enough memory, disk space and room for temporary writes.
2. Restore into an isolated network. Keep physical devices, scheduled tasks and external notifications disconnected.
3. Resolve a test name, open the automation interface and read a known database record.
4. Run a synthetic workflow against the restored data. Test the proxy locally with outside access disabled.
5. Stop the clock when all required operations pass. Record failed checks, elapsed time and cleanup separately.

For example, detection and access take 8 minutes, rebuilding takes 32 and service checks take 11. That gives 51 minutes for this fictional drill. A time target remains an estimate until a drill measures it.

## Match the workload to its state

| Workload | What has to survive | What a useful restore proves |
| --- | --- | --- |
| [FreshRSS](../examples/freshrss/README.md) | Application data and the feed database | A test account can read a known saved article. |
| [Readeck](../examples/readeck/README.md) | The data volume and settings | A saved article and PDF link survive a restart. Use a fresh volume to test a backup separately. |
| [n8n with PostgreSQL](../examples/rebuild-rehearsal/README.md) | Workflow definitions and the database rows they use | A rebuilt webhook recognizes restored records and accepts a new one. |
| [PostgreSQL with WAL-G](../examples/wal-g/README.md) | A base backup and WAL covering the target time | A committed row before the target exists. A row after it is absent. |
| [A Proxmox guest](../examples/proxmox-backup-server/README.md) | Guest definition, included disks, and separate copies of omitted mounts | A guest starts in isolation and serves a known record. This edition has no synthetic whole-guest restore result. |

## Rehearse a service restore

This walkthrough uses the [FreshRSS example](../examples/freshrss/README.md) with SQLite. Run the commands in that directory. Use disposable data, such as a test account and an empty category you can recognize. Use a private backup directory. The archive can contain credentials and account data.

```sh
backup_dir=$(mktemp -d)
docker compose stop freshrss
docker compose run --rm --no-deps -T --entrypoint tar freshrss \
  -C /var/www/FreshRSS/data -cf - . > "$backup_dir/data.tar" &&
  (cd "$backup_dir" && shasum -a 256 data.tar > data.tar.sha256)
docker compose up --detach --wait
```

Check each command before continuing. Stopping FreshRSS pauses writes during the archive. For a separate database, use its supported backup tool and record the versions needed to restore it.

Choose a fresh Compose project name and a free port for the restore. Run the extraction only against a new volume. Verify the checksum before extracting.

```sh
(cd "$backup_dir" && shasum -a 256 -c data.tar.sha256) &&
  docker compose -p freshrss-restore-drill run --rm --no-deps -T \
    --entrypoint tar freshrss -C /var/www/FreshRSS/data -xpf - < "$backup_dir/data.tar" &&
  FRESHRSS_PORT=18081 docker compose -p freshrss-restore-drill up --detach --wait
```

Open <http://localhost:18081>. Log in with the test account and look for the category. Check the result before you stop the drill with `docker compose -p freshrss-restore-drill down`. Keep archives outside the checkout and store any required recovery keys separately.

Practice the offsite backup pattern locally with the [Restic example](../examples/restic-backup/README.md). It restores a synthetic export into an empty directory and checks that the files match.

## Recover PostgreSQL to a point in time

A logical dump helps recover a database or table as it existed at export time. For point-in-time recovery, WAL-G keeps a base backup and archives changes from the PostgreSQL write-ahead log.

1. Prepare a disposable database. Insert one fixture row before the recovery target and another after it.
2. Check that a base backup and the required log segments cover the target time.
3. Restore and replay the logs to the target in an isolated instance. Check that only the first row exists.

Use a separate PostgreSQL instance for this drill. The FreshRSS exercise uses SQLite.

## Rehearse a guest restore

1. Inspect the guest backup for included disks and mount points. Back up any omitted data separately. Proxmox container bind mounts need their own backup.
2. Choose a backup from separate storage. Restore it to an unused guest ID and keep automatic startup off.
3. Disconnect its network interfaces before boot or attach them to an isolated test network. Keep device control and outbound automation disabled.
4. Check the application, its data, and a representative read. Confirm you can access recovery keys without the original guest.
5. Record the backup age, recovery time, and any missing data. Keep the live guest in service during the drill.

I tested the FreshRSS archive with a disposable account. The restored copy started in a fresh volume and had the saved category and an article. I have also rehearsed isolated guest and point-in-time recovery in my own lab. This edition did not rerun those two procedures with public fixtures.

See [Proxmox Backup and Restore](https://pve.proxmox.com/pve-docs/chapter-vzdump.html) and [Restic restore instructions](https://restic.readthedocs.io/en/stable/050_restore.html).
