# Follow a log through Alloy and Loki

Trace a sample log from a file to a query result. Alloy reads a fixture created inside its container. Loki stores the entry and lets you find it by its `job` label.

This example uses synthetic data, no host mounts, and no Docker socket. The Loki query port listens on loopback. The example disables usage reporting in both containers.

## Run

Install Docker with the Compose plugin and have `curl` available. Run these commands from this directory.

```sh
docker compose config --quiet
docker compose up -d
curl -fsS --max-time 3 --retry 12 --retry-delay 2 --retry-all-errors \
  http://127.0.0.1:13100/ready
```

## Find the log

```sh
curl -fsSG http://127.0.0.1:13100/loki/api/v1/query_range \
  --data-urlencode 'query={job="fixture"} |= "synthetic log rehearsal completed"' \
  --data-urlencode 'limit=5'
```

Look for `synthetic log rehearsal completed` in the response. If the results are empty, wait a few seconds for Alloy to send the entry and repeat the query. If it stays empty, run `docker compose logs alloy loki`.

## Clean up

```sh
docker compose down
```

The example does not configure persistent storage. The sample log is recreated on a new run.

## What I checked

I ran both containers and found the expected line in Loki. A query for an unrelated label returned no results. I stopped and removed the test containers.

[Grafana Alloy](https://github.com/grafana/alloy) · [Grafana Loki](https://github.com/grafana/loki)
