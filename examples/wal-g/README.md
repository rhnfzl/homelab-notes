# Recover PostgreSQL to a restore point with WAL-G

Take a physical PostgreSQL backup, archive its write-ahead log, then recover to a named restore point. The restore keeps the fixture written before that point and leaves out the one written after it.

## Start an isolated database

Use Docker with Compose and BuildKit on ARM64 or AMD64. Run from this directory. The build downloads the PostgreSQL image and a WAL-G release binary with a pinned SHA-256 checksum. The running container has no external network and uses only its own disposable database and archive volumes.

```sh
docker compose config --quiet
docker compose up --build --detach --wait
```

## Rehearse recovery

```sh
docker compose exec -T --user postgres database sh -es < rehearse.sh
```

The script creates the fixture table and pushes a base backup. It writes a row, makes a restore point, then writes a second row. It waits for PostgreSQL to archive that log segment. WAL-G fetches the base backup into a fresh directory. PostgreSQL replays the archived log and promotes the recovered copy at the restore point. The copy runs on its own local socket, then the script stops it.

Expect `The source has both markers. The restored copy contains only the marker before the target.` The `archive_mode` and `archive_command` settings in Compose show how PostgreSQL calls WAL-G. `WALG_FILE_PREFIX` keeps this example in local storage. The database and archive share one Docker engine. A durable backup needs a separate storage failure domain and access controls.

## Clean up

```sh
docker compose down --volumes
```

This removes both temporary volumes. Start with new volumes before repeating the drill.

I built the ARM64 image, completed the base backup and WAL archive, recovered the copy, and checked that the source and restored row counts differed as expected. I removed both test volumes. This example uses local storage and PostgreSQL 16. It does not test any cloud storage provider. [WAL-G for PostgreSQL](https://github.com/wal-g/wal-g/blob/master/docs/PostgreSQL.md) · [Filesystem storage](https://github.com/wal-g/wal-g/blob/master/docs/STORAGES.md).
