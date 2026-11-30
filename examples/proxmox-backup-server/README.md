# Create a Proxmox Backup Server datastore

Give a disposable backup server its own storage and confirm that a file can be recovered. This checks storage, authentication, and file recovery before you use the server for guest backups.

## Prepare the backup server

Use a separate x86-64 VM on an isolated network. Install Proxmox Backup Server from the official ISO. Attach and mount a new filesystem at `/mnt/pbs-fixture`. Use a filesystem supported by Proxmox Backup Server. The mounted filesystem needs room for the datastore and its metadata.

Copy `create-datastore.sh` to the VM. On its console, review the script and run it as root:

```sh
sh create-datastore.sh
proxmox-backup-manager datastore list
```

The script checks that its backing filesystem is mounted and refuses an existing target path. The list should show `homelab-fixture` at `/mnt/pbs-fixture/homelab-fixture`. Create a disposable `fixture-operator@pbs` user. Grant the `DatastoreBackup` role on `/datastore/homelab-fixture` for that user.

## Back up and restore a file

Use a Linux client with `proxmox-backup-client` installed. Use the hostname and certificate fingerprint from the isolated test VM. This address is synthetic. Replace it with the address of that VM on your test network.

```sh
export PBS_REPOSITORY='fixture-operator@pbs@pbs.example.test:homelab-fixture'
printf 'Fingerprint from test server console: '
IFS= read -r PBS_FINGERPRINT
export PBS_FINGERPRINT
fixture_dir=$(mktemp -d)
restore_dir=$(mktemp -d)
printf 'A synthetic backup check\n' > "$fixture_dir/sample.txt"
proxmox-backup-client backup "fixture.pxar:$fixture_dir" --backup-id homelab-fixture
proxmox-backup-client snapshot list
```

Enter the disposable password at the prompt. Copy the test snapshot ID from the list and restore it into the empty directory:

```sh
printf 'Snapshot ID: '
IFS= read -r snapshot
proxmox-backup-client restore "$snapshot" fixture.pxar "$restore_dir"
cmp "$fixture_dir/sample.txt" "$restore_dir/sample.txt"
```

`cmp` should exit with status zero. Keep guest backups separate from this synthetic file test. Use the [guest restore walkthrough](../../docs/backups.md#rehearse-a-guest-restore) when rehearsing a Proxmox guest restore.

## Clean up

Remove the two disposable temporary directories after checking their contents. Clear `PBS_REPOSITORY` and `PBS_FINGERPRINT` from the shell. Shut down the test VM and remove it and its dedicated fixture disk when finished.

## What I checked

I checked the script syntax and reviewed the commands against the Proxmox documentation. Creating a datastore, using the client, and restoring a guest require an isolated Proxmox environment. I have not run those steps for this example. [Installation](https://pbs.proxmox.com/docs/installation.html) · [Datastores](https://pbs.proxmox.com/docs/storage.html) · [Backup client](https://pbs.proxmox.com/docs/backup-client.html).
