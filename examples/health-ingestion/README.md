# Store synthetic readings from an n8n webhook

Send synthetic readings to an authenticated n8n webhook and check which ones PostgreSQL stores. Run this example to test a write, a repeated delivery, or a rejected event without collecting health data.

## Run and check

Install Docker with the Compose plugin and `openssl`. In this directory, create `.env` once. This command keeps the three generated values in a local file with restricted permissions. It refuses to overwrite an existing `.env`.

```sh
(
  umask 077
  set -C
  printf 'HEALTH_FIXTURE_ADMIN_PASSWORD=%s\nHEALTH_FIXTURE_WRITER_PASSWORD=%s\nHEALTH_FIXTURE_WEBHOOK_KEY=%s\n' \
    "$(openssl rand -hex 24)" "$(openssl rand -hex 24)" "$(openssl rand -hex 24)" > .env
)
docker compose config --quiet
docker compose up --detach --wait
docker compose exec -T workflow node - < check.js
```

The check starts from an empty database volume. It sends three [synthetic readings](check.js) and expects three HTTP `201` responses. A retry returns `200`. An event with a reused ID and a changed value returns `409`. Invalid input returns `400`. n8n rejects a missing webhook key with `403`.

Read the saved rows through the sample read-only role.

```sh
docker compose exec -T database psql -X -U fixture_admin -d health_fixture \
  -v ON_ERROR_STOP=1 -c 'SET ROLE fixture_reader; SELECT count(*) FROM fixture.readings;'
```

Expect `3`. The webhook authenticates with a generated header value. The n8n database login can call a single write function. A role without login owns the function and has permission to read and insert fixture rows. PostgreSQL uses a unique event ID to prevent a retry from adding another row. See the [schema](schema.sql) for the fields and grants.

## Stop and check persistence

```sh
docker compose down
docker compose up --detach --wait
docker compose exec -T database psql -X -U fixture_admin -d health_fixture \
  -v ON_ERROR_STOP=1 -c 'SET ROLE fixture_reader; SELECT count(*) FROM fixture.readings;'
docker compose down
```

The `readings` volume retains the three rows. Keep `.env` with this lab while you use the volume. `docker compose down --volumes` deletes the example's database volume and its rows. To repeat the initial check, start with a new empty volume.

The containers share an internal network. Compose publishes no ports. n8n seeds its workflow and local credentials into temporary storage. Workflow executions are configured to discard payload history.

I tested all the HTTP responses and verified that the writer cannot read the table and the reader cannot change it. I read the same three rows after container replacement and after restoring a data-only dump into a second PostgreSQL instance.

Use the [Health Auto Export setup](health-auto-export.md) to see how the client connects to a private receiver. This fixture exercises the server's normalized HTTP contract. Use a separate adapter for Health Auto Export JSON. [n8n Webhook node](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/) · [n8n PostgreSQL node](https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.postgres/)
