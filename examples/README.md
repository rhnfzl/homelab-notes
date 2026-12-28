# Reusable configurations and examples

Use sample data and disposable credentials. Each guide describes its prerequisites and what I checked. Some configurations need a separate guest, a test account, or an underlying platform.

## Network and access

| Service | Example | What to verify |
| --- | --- | --- |
| AdGuard Home and Unbound | [Filter and forward DNS](dns-resolver/README.md) | Verify the resolver answers an allowed name and the filter blocks another. |
| NGINX Proxy Manager | [Route a test hostname](nginx-proxy-manager/README.md) | Reach a fixture through the matching host and reject another host. |
| Cloudflare Tunnel | [Validate ingress](cloudflare-tunnel/README.md) | Check rule matching and the local origin before enrolling a tunnel. |
| Tailscale | [Set up a userspace node](tailscale/README.md) | Start a disposable node and verify the local origin before enrollment. |
| Home Dashboard pattern | [Configure a status directory](home-dashboard/README.md) | Stop a fixture service and see the status change while the directory stays up. |
| Homepage | [Configure the fallback directory](homepage/README.md) | Render sample cards and reject an unapproved hostname. |

## Automation and data

| Service | Example | What to verify |
| --- | --- | --- |
| Home Assistant | [Read an MQTT event](mqtt-bridge/home-assistant.md) | Publish a synthetic event and verify the sensor state changes. |
| Mosquitto | [Send an MQTT event](mqtt-bridge/README.md) | Publish a synthetic event and read it back with a separate account. |
| MQTT bridge | [Transform a synthetic event](mqtt-bridge/bridge-transform.md) | Forward one valid field and drop invalid input. |
| ebusd | [Decode a synthetic bus frame](ebusd/README.md) | Validate a message definition and decode sample bytes without a device. |
| n8n | [Classify a reading](workflow/README.md) | Run a workflow and compare results above and below a threshold. |
| Health data workflows | [Store a synthetic webhook event](health-ingestion/README.md) | Reject invalid input and store one row for each event ID. |
| Health Auto Export | [Set up a test export](health-ingestion/health-auto-export.md) | Select the REST or MQTT settings for a dedicated test destination. |
| Grafana and PostgreSQL | [Energy dashboard](energy-dashboard/README.md) | [Spot an overdue stream](energy-dashboard/README.md#spot-a-stalled-writer) and [find an incomplete cost total](energy-dashboard/README.md#find-an-incomplete-cost-total). |
| TimescaleDB | [Use a hypertable](energy-dashboard/timescale.md) | Initialize and inspect the sample hypertable in a separate database. |
| pgAdmin 4 | [Connect to a sample database](pgadmin/README.md) | Load a sample connection and check what the read-only account can do. |

## Applications and reading

| Service | Example | What to verify |
| --- | --- | --- |
| FreshRSS | [Feed reader](freshrss/README.md) | Fetch a feed and restore its data into a fresh volume. |
| Readeck | [Read later](readeck/README.md) | Save an article and a PDF link and find them after a restart. |
| Karakeep | [Search saved bookmarks](karakeep/README.md) | Save and search a text bookmark, then find it after recreating the containers. |
| CouchDB | [Store and retrieve a document](couchdb/README.md) | Reject an anonymous write and check that a saved document persists. |
| changedetection.io | [Price watch](price-watch/README.md) | Detect a price change while ignoring a heading change. |
| Price relay | [Configure a watch threshold](price-relay/README.md) | Select qualifying offers and [replay a restored queue](price-relay/README.md#replay-a-restored-queue) without duplicate alerts. |
| Gramps Web | [Restore a family tree](gramps-web/README.md) | Restore two fictional people and their relationship into a second instance. |
| Forgejo | [Host a Git repository](forgejo/README.md) | Create and clone a private repository, then fetch the same commit after a restart. |
| LiteLLM | [Route a model request](litellm/README.md) | Return a fixed reply for a known alias and reject an unknown alias without a provider connection. |
| Feed generator | [RSS output](feed-generation/README.md) | Serve synthetic RSS and observe cache misses and hits. |
| RSSHub and Redis | [Read and cache a route](rsshub/README.md) | Read a synthetic feed and inspect its cache entry. |
| Readability | [Extract the article body](readability/README.md) | Keep the sample article and omit its navigation and footer. |

## Operations and publishing

| Service | Example | What to verify |
| --- | --- | --- |
| Proxmox VE | [Preview a disposable guest](proxmox-ve/README.md) | Check the template, storage, and guest ID before creating a stopped guest. |
| n8n, PostgreSQL, and Restic | [Rebuild across services](rebuild-rehearsal/README.md) | Start a new Linux guest, recover sample data into fresh storage, and replay an event. |
| Uptime Kuma | [Uptime monitoring](uptime-monitor/README.md) | Stop a fixture service and observe failure and recovery. |
| Beszel | [Resource monitoring](beszel/README.md) | Enroll an isolated agent and check that the hub records a sample. |
| Glances | [Read Linux metrics](glances/README.md) | Query counters without a host mount. |
| Loki and Alloy | [Log collection](observability/README.md) | Send a synthetic log through a collector and query it in the log store. |
| VictoriaMetrics, Alloy, and Grafana | [Host storage metrics](storage-metrics/README.md) | Scrape fabricated metrics and filter out a stale reading in Grafana. |
| Restic | [Backup and restore](restic-backup/README.md) | Restore a sample export and compare the restored bytes. |
| WAL-G | [Point-in-time recovery](wal-g/README.md) | Restore the row written before the target time. |
| Proxmox Backup Server | [Datastore setup](proxmox-backup-server/README.md) | Configure a disposable datastore and rehearse a file restore. |
| Semaphore UI | [Keep a project after replacement](semaphore-ui/README.md) | Sign in and find the sample project again. |
| Portainer | [Keep a local account after replacement](portainer/README.md) | Sign in again and confirm that no Docker engine is attached. |
| Terraform, Ansible, and Renovate | [Infrastructure as code](infrastructure-as-code/README.md) | Mock a guest plan, apply local settings twice, and [replay image-tag observations](infrastructure-as-code/README.md#replay-a-mutable-tag-offline). |
| GitHub Actions runner | [Check a disposable runner](ci-runner/README.md) | Run a manual Linux job and verify the job user. |
| Website publishing | [Build and check a release](site-publishing/README.md) | Reject a stale revision and keep an internal marker out of the build. |

See the [service catalogue](../catalogue/README.md) for how these patterns fit the lab.
