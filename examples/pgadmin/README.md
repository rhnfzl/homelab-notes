# Query sample readings in pgAdmin 4

Open a disposable PostgreSQL database in pgAdmin. Use a reader account to check two sample rows and verify that it cannot change the table.

## Start the database and pgAdmin

Use Docker with Compose and OpenSSL. Run from this directory. Keep the generated `.env` file private. The command protects any existing file.

```sh
(
  umask 077
  set -C
  {
    printf 'PGADMIN_DEMO_PASSWORD=%s\n' "$(openssl rand -hex 24)"
    printf 'PGADMIN_DB_PASSWORD=%s\n' "$(openssl rand -hex 24)"
    printf 'PGADMIN_READER_PASSWORD=%s\n' "$(openssl rand -hex 24)"
  } > .env
)
docker compose config --quiet
docker compose up --detach --wait
```

Open <http://127.0.0.1:15050>. Sign in as `operator@lab.example.test` with `PGADMIN_DEMO_PASSWORD`. Open the preconfigured server **Sample reports**. Enter `PGADMIN_READER_PASSWORD` at the database password prompt. The server list does not store that password. Set `PGADMIN_PORT` in `.env` if you need another loopback port.

## Check the query and permissions

Open `demo_reports` in **Query Tool**. Run this query:

```sql
SELECT count(*) AS readings, sum(reading) AS total FROM public.sample_readings;
```

Expect two readings and a total of `46`. Run `DELETE FROM public.sample_readings;` against this disposable database only. PostgreSQL should reject it for `report_reader`. Repeat the `SELECT` and confirm the two rows remain.

The fixture database listens on the Compose network. Its reader permissions and sample rows are created when PostgreSQL initializes the volume. Keep the example separate from any live server.

## Clean up

```sh
docker compose down
```

The `pgadmin-data` and `database-data` volumes keep the app settings and fixture database. Use `docker compose down --volumes` to delete both, then remove this exercise's `.env` file.

I started both containers and confirmed that pgAdmin imported the sample server. I used `psql` to check the returned rows, the denied delete, and the unchanged count. The browser's Query Tool steps are illustrative.

[pgAdmin container deployment](https://www.pgadmin.org/docs/pgadmin4/latest/container_deployment.html) · [Server definitions](https://www.pgadmin.org/docs/pgadmin4/latest/import_export_servers.html).
