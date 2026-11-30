# Store time-series readings with TimescaleDB

Use a TimescaleDB hypertable for the synthetic readings in the [energy dashboard exercise](README.md). A hypertable splits the table into time-based chunks. The existing read-only Grafana role queries the same table.

Set the three disposable passwords from the [dashboard setup](README.md). Run these commands in `examples/energy-dashboard`. Use the separate `homelab-timescale-example` project so Docker gives this database a fresh volume.

```sh
docker compose -p homelab-timescale-example -f compose.yaml -f timescale.compose.yaml up --detach --wait database
docker compose -p homelab-timescale-example -f compose.yaml -f timescale.compose.yaml \
  exec -T database psql -U demo_admin -d energy_demo -Atc \
  "SELECT hypertable_name FROM timescaledb_information.hypertables WHERE hypertable_schema = 'telemetry'"
```

Expect `readings`. Use the same Compose flags to start Grafana if you want to see the sample chart. Run Grafana on an unused loopback port.

```sh
docker compose -p homelab-timescale-example -f compose.yaml -f timescale.compose.yaml down --volumes
```

This removes only the disposable Timescale example's volumes. The overlay initializes a fresh database. Check compatibility and take a recovery copy before changing an existing database.

The Compose configuration passed locally. Docker Hub rate limits blocked a pull of the packaged image. I built the same TimescaleDB release from its upstream source for the local runtime check. The hypertable contained 144 readings, and the reader account could query them but could not delete them.
