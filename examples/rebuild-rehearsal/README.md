# Rebuild a workflow and recover its data

This rehearsal starts a disposable Linux guest and checks that a rebuilt workflow can use restored data. It sends three synthetic readings to n8n, which writes them to PostgreSQL. Restic saves a logical export of those rows.

The script removes the original application and its volume after it verifies the backup. It then starts the same application with new credentials and an empty database. Once it restores the rows, the webhook must recognize all three original events and accept a fourth.

## Start a disposable guest

Use a clean checkout, Git, Bash, and [Lima](https://lima-vm.io/docs/examples/containers/docker/) with a supported VM driver. Allow 4 GiB of memory, 12 GiB of guest disk, and outbound access for OS, Docker, and image downloads.

Run these commands from the repository root. The instance uses a separate Lima directory and has no shared mounts, forwarded agent, or published application ports.

```bash
export LIMA_HOME
LIMA_HOME=$(mktemp -d /tmp/homelab-rebuild.XXXXXX)
limactl start --yes --name=rebuild --cpus=2 --memory=4 --disk=12 --mount-none \
  --timeout=10m --set='.portForwards = [{"proto":"any","ignore":true}] | .ssh.forwardAgent = false | .ssh.loadDotSSHPubKeys = false' \
  template:docker
```

## Run the rehearsal

Copy only the listed example files from the checked-out commit. The script uses the local rootless Docker socket inside the guest. It leaves the n8n and PostgreSQL containers on an internal Compose network. Restic runs without networking.

```bash
set -o pipefail
git archive HEAD \
  examples/rebuild-rehearsal/run.sh examples/restic-backup/compose.yaml \
  examples/health-ingestion/{compose.yaml,check.js,schema.sql,seed-credentials.js,workflow.json} |
  limactl shell --workdir /tmp rebuild bash -ec \
    'cd "$(mktemp -d)"; tar -xf -; bash examples/rebuild-rehearsal/run.sh'
```

Look for `Recovery database starts empty.` Three replayed events should return `200, duplicate`. The new event should return `201, accepted`. A failed check exits with an error. The script removes its Compose projects and volumes at exit.

## Remove the guest

Use the same shell and the temporary `LIMA_HOME` from setup. These commands stop and delete only the disposable `rebuild` guest.

```bash
limactl stop rebuild
limactl delete rebuild
```

## What this covers

I ran the full sequence in a fresh Ubuntu guest on Apple Silicon. It covered service startup, ingestion, backup integrity, restore into a new volume, and application behavior after restore. The Restic repository shares the guest disk. This exercise covers application-data recovery, with [a separate walkthrough for Proxmox guest recovery](../../docs/backups.md#rehearse-a-guest-restore).
