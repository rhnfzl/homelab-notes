# Back up and restore service data with Restic

Make an encrypted snapshot of a synthetic service export and verify that you can recover it. I use this backup pattern for selected service files. The example uses a local Docker volume and does not connect to offsite storage.

## Create the snapshot

Install Docker with the Compose plugin. Run these commands once from this directory in a shell with OpenSSL.

```sh
(
  umask 077
  set -C
  openssl rand -hex 24 > .restic-password
)
mkdir restored
docker compose config --quiet
docker compose run --rm restic init
docker compose run --rm -T restic backup --stdin --stdin-filename service.txt < sample/service.txt
docker compose run --rm restic snapshots
```

Keep the password file private. Restic needs the same password to open the repository. The shell sends a completed export to Restic on standard input. The container has no mount for the original file.

## Restore and check

Use the empty `restored/` directory created above.

```sh
docker compose run --rm restic check --read-data
docker compose run --rm restic restore latest --target /restored --overwrite never
cmp sample/service.txt restored/service.txt
```

`check --read-data` verifies the stored data. A successful `cmp` checks that the restored file matches the input. The commands exit after each operation. `docker compose down` keeps the repository volume.

## What I checked

I initialized a disposable local repository, saved one snapshot, and checked every data pack. The restored file matched the input bytes. I did not test an offsite storage account.

For a real service, first make a consistent export using the application's backup procedure. Check that the export completed before passing it to Restic. Keep recovery keys separately accessible and test a restore from your offsite copy as well.

See [Restic installation](https://restic.readthedocs.io/en/stable/020_installation.html) and the [restore guide](https://restic.readthedocs.io/en/stable/050_restore.html).
