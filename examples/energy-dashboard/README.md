# Energy dashboard

See a day of synthetic power readings in Grafana. The example follows the same pattern as the homelab's dashboards. A database holds the readings, and Grafana connects with a read-only account.

The example uses plain PostgreSQL and fixed sample data. It needs no meters, automation service, or TimescaleDB extension.

## Run it

Install Docker with the Compose plugin. Run these commands from this directory in a shell with OpenSSL. Create the local password file once. Keep it for as long as you keep the volumes.

```sh
(
  umask 077
  set -C
  {
    printf 'DB_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 24)"
    printf 'READINGS_VIEWER_PASSWORD=%s\n' "$(openssl rand -hex 24)"
    printf 'GRAFANA_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 24)"
  } > .env
)
docker compose config --quiet
docker compose up --detach --wait
```

Open [Synthetic household power](http://localhost:3000/d/synthetic-household-power). Sign in as `admin` using `GRAFANA_ADMIN_PASSWORD` from your local `.env`.

The dashboard shows 144 readings at ten-minute intervals. Its time range is fixed to the sample day. The chart measures power in watts. Energy use would require combining power with elapsed time.

The database port stays on the Compose network. Grafana listens on loopback. Set `GRAFANA_PORT` in `.env` if you need a different local port. This is a local example with no database TLS.

## Spot a stalled writer

With the example database running, query fixed sample timestamps. The query does not write any data.

```sh
docker compose exec -T database psql -X -v ON_ERROR_STOP=1 -U demo_admin -d energy_demo \
  -At < freshness.sql
```

Look for `energy|fresh`, `heating|stale`, and `weather|missing`. The expected stream list keeps missing data visible. A dashboard query over actual rows alone could hide that stream.

## Find an incomplete cost total

Run this read-only query against the example database. It uses three fictional hours of imported energy in kWh. Each rate is in cents per kWh. The final hour has a real zero price.

```sh
docker compose exec -T database psql -XAt -v ON_ERROR_STOP=1 -U demo_admin -d energy_demo <<'SQL'
WITH hours(slot, kwh, rate) AS (
  VALUES (1, 2, 20), (2, 3, NULL), (3, 1, 0)
), coverage AS (
  SELECT count(*) FILTER (WHERE kwh IS NULL) AS missing,
         count(*) FILTER (WHERE kwh > 0 AND rate IS NULL) AS unpriced,
         sum(kwh * rate) AS subtotal
  FROM generate_series(1, 3) AS expected(slot)
  LEFT JOIN hours USING (slot)
)
SELECT missing, unpriced, subtotal,
       CASE WHEN missing + unpriced = 0 THEN subtotal::text ELSE 'incomplete' END
FROM coverage;
SQL
```

Expect `0|1|40|incomplete`. All meter readings arrived. The sum skips the unpriced hour and shows only 40 cents.

- Replace `(2, 3, NULL)` with `(2, 3, 10)`. Expect `0|0|70|70`.
- Remove the second tuple entirely. Expect `1|0|40|incomplete`. Starting from the expected hours makes the gap visible.

This example assumes one record per slot and excludes fees and export credits. See the [cost checks](../../docs/runbooks/energy-dashboard.md#when-the-readings-look-right-but-the-cost-looks-low) for a full day.

## Replay a late event

Use the running database to [replay two fabricated events](cutover.sql). The first export misses an event that appears after its checkpoint advances. A second export replays an overlapping window and uses the same event key to skip the repeat.

```sh
docker compose exec -T database psql -XqAt -v ON_ERROR_STOP=1 \
  -U demo_admin -d energy_demo < cutover.sql
```

Expect `checkpoint only|1`, then `after overlap|2`. The final lines list both event IDs once. The exercise only creates temporary tables and rolls back the transaction.

## What I checked

Both containers passed their health checks. Grafana opened its data source and returned 144 readings through the provisioned dashboard query. The same database account could read the table and was denied a delete. In a disposable PostgreSQL project, the freshness query returned all three expected statuses. Moving the sample timestamp ahead of the check time returned `future timestamp`.

## Stop it

```sh
docker compose down
```

This keeps both volumes. The sample data and initial accounts are created on first start. Changing `.env` alone does not rotate the passwords.

See [Grafana's PostgreSQL provisioning guide](https://grafana.com/docs/grafana/latest/datasources/postgres/configure/) and [Docker's PostgreSQL image documentation](https://hub.docker.com/_/postgres).
