# Follow storage metrics through Alloy and VictoriaMetrics

Grafana shows a host reading only while its source timestamp is fresh. Alloy scrapes two fabricated pool readings from a text file. VictoriaMetrics stores the samples. Grafana uses its provisioned Prometheus data source to query them.

The example only collects the named fixture metrics. No host disks, device files, or Docker socket are mounted. VictoriaMetrics is reachable on the Compose network. Grafana binds to loopback and requires the password you supply.

## Run

Install Docker Compose, `curl`, `jq`, and `openssl`. Run commands from this directory. Choose a free loopback port in Compose if port 18300 is in use.

```sh
export GRAFANA_ADMIN_PASSWORD
GRAFANA_ADMIN_PASSWORD=$(openssl rand -hex 24)
docker compose config --quiet
docker compose up -d
```

Open <http://127.0.0.1:18300>. Sign in as `admin` with the disposable password, then open Explore and select **Storage fixture**. Use an instant query.

## Check fresh and stale readings

```promql
fixture_storage_used_percent
```

Expect `sample-fresh` at 68 and `sample-stale` at 84. Both samples arrived recently. Only one reports a recent source reading.

```promql
fixture_storage_used_percent
  and on (instance, pool)
    ((time() - fixture_storage_last_read_seconds >= 0)
     and (time() - fixture_storage_last_read_seconds < 300))
```

Expect only `sample-fresh` at 68. The old timestamp drops out even while Alloy keeps scraping successfully. An absent timestamp also excludes the reading. The lower bound excludes a timestamp ahead of the query clock.

For a command-line check, query through Grafana's data source proxy while the fresh fixture is less than five minutes old.

```sh
endpoint=http://127.0.0.1:18300/api/datasources/proxy/uid/storage-fixture/api/v1/query
query='fixture_storage_used_percent and on (instance, pool) ((time() - fixture_storage_last_read_seconds >= 0) and (time() - fixture_storage_last_read_seconds < 300))'
curl -fsS -u "admin:$GRAFANA_ADMIN_PASSWORD" -G "$endpoint" \
  --data-urlencode "query=$query" |
  jq -e '.status == "success" and
    (.data.result | map([.metric.pool, .value[1]]) == [["sample-fresh", "68"]])'
```

If the API is still starting or has no samples, retry after a few seconds. If the fresh sample aged out, run `docker compose restart alloy` to recreate its source timestamp. Use `docker compose logs alloy metrics grafana` if the query still fails. Choose a freshness window that accounts for both your producer's schedule and scrape delays.

## Clean up

```sh
docker compose down
```

The named metrics volume retains sample data for another run. Use `docker compose down --volumes` instead when you want to remove this project's fixture volume as well. Grafana's fixture settings are provisioned from the repository and its container state is disposable.

See the [Proxmox storage runbook](../../docs/runbooks/service-operations.md#check-proxmox-storage-headroom), [Alloy textfile collector](https://grafana.com/docs/alloy/latest/reference/components/prometheus/prometheus.exporter.unix/), and [VictoriaMetrics API](https://docs.victoriametrics.com/victoriametrics/url-examples/).
