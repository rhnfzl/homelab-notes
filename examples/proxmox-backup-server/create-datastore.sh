#!/bin/sh
set -eu

datastore=homelab-fixture
mount_root=/mnt/pbs-fixture
target=$mount_root/$datastore

if [ "$(id -u)" -ne 0 ] || ! command -v proxmox-backup-manager >/dev/null 2>&1; then
  printf 'Run this on the disposable Proxmox Backup Server as root.\n' >&2
  exit 1
fi
if [ -L "$mount_root" ] || ! mountpoint -q "$mount_root"; then
  printf 'Mount the separate fixture filesystem at %s first.\n' "$mount_root" >&2
  exit 1
fi
if [ -e "$target" ] || [ -L "$target" ]; then
  printf 'Choose an unused datastore path. This path already exists: %s\n' "$target" >&2
  exit 1
fi

printf 'Create datastore %s at %s\n' "$datastore" "$target"
exec proxmox-backup-manager datastore create "$datastore" "$target"
