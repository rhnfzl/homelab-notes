# Service catalogue

I use this lab to run my home, read and save things, and maintain the services I rely on. This is an inventory of the software and what I use it for. The [architecture guide](../docs/architecture.md) explains how the parts fit together.

This inventory draws on my deployment configuration and a point-in-time check of guest services. Each entry links to a guide and reusable settings. The examples use sample data and document the checks I ran.

<!-- service-catalogue:start -->
- [Platform, network and access](#platform-network-and-access)
- [Home automation, energy and health](#home-automation-energy-and-health)
- [Reading, notes and personal apps](#reading-notes-and-personal-apps)
- [Workflows and development](#workflows-and-development)
- [Monitoring and recovery](#monitoring-and-recovery)

## Platform, network and access

| Service | What I use it for | Guide or example | Reusable configuration |
| --- | --- | --- | --- |
| Proxmox VE | Runs the virtual machines and system containers that separate application, network and operations workloads. | [Architecture](../docs/architecture.md), [native guest setup](../examples/proxmox-ve/README.md) | [Guarded guest setup](../examples/proxmox-ve/create_fixture.py) |
| Docker Compose | Defines multi-container applications and their persistent data. I use it to repeat deployments without configuring each container by hand. | [Standalone examples](../examples/README.md) | [Small Compose file](../examples/freshrss/compose.yaml) |
| AdGuard Home | Resolves local service names and filters DNS requests from clients. | [DNS example](../examples/dns-resolver/README.md), [network runbook](../docs/runbooks/network-paths.md#adguard-home-and-unbound) | [Filter settings](../examples/dns-resolver/AdGuardHome.yaml) |
| Unbound | Performs recursive DNS resolution upstream of the filter. | [DNS example](../examples/dns-resolver/README.md), [network runbook](../docs/runbooks/network-paths.md#adguard-home-and-unbound) | [Resolver settings](../examples/dns-resolver/unbound.conf) |
| NGINX Proxy Manager | Routes HTTP requests to their application backends and provides a central place to manage TLS. | [Proxy example](../examples/nginx-proxy-manager/README.md), [proxy runbook](../docs/runbooks/network-paths.md#nginx-proxy-manager) | [Compose](../examples/nginx-proxy-manager/compose.yaml) |
| Cloudflare Tunnel | Connects selected web applications to an external entry point through an outbound connector. | [Tunnel example](../examples/cloudflare-tunnel/README.md), [tunnel runbook](../docs/runbooks/network-paths.md#cloudflare-tunnel) | [Ingress rules](../examples/cloudflare-tunnel/ingress.yaml) |
| Tailscale | Provides a separate route to tools that need remote maintenance access. | [Tailscale example](../examples/tailscale/README.md), [remote access runbook](../docs/runbooks/network-paths.md#tailscale) | [Userspace Compose](../examples/tailscale/compose.yaml) |
| Home Dashboard | Gives me a place to find the services and check their status. | [Synthetic service directory](../examples/home-dashboard/README.md), [dashboard checks](../docs/runbooks/network-paths.md#home-dashboard-and-homepage) | [Sample service directory](../examples/home-dashboard/directory.json) |
| Homepage | Provides a fallback service directory. | [Homepage example](../examples/homepage/README.md), [dashboard checks](../docs/runbooks/network-paths.md#home-dashboard-and-homepage) | [Sample service cards](../examples/homepage/config/services.yaml) |

## Home automation, energy and health

| Service or workflow | What I use it for | Guide or example | Reusable configuration |
| --- | --- | --- | --- |
| Home Assistant | Receives device state, applies home automations, and exposes state changes to other workflows. | [MQTT sensor example](../examples/mqtt-bridge/home-assistant.md), [device-to-dashboard flow](../docs/architecture.md#from-a-device-to-a-dashboard) | [MQTT sensor settings](../examples/mqtt-bridge/home-assistant.yaml) |
| ebusd | Bridges heating-system bus readings into the automation stack. | [ebusd exercise](../examples/ebusd/README.md), [heating readings](../docs/runbooks/energy-dashboard.md#heating-readings-from-ebusd) | [Message definition](../examples/ebusd/messages/demo.csv) |
| Mosquitto | Receives messages so senders and the workflows that consume events can operate independently. | [MQTT example](../examples/mqtt-bridge/README.md), [health data flow](../docs/runbooks/health-data.md) | [Broker settings](../examples/mqtt-bridge/mosquitto.conf) |
| Health MQTT Bridge | Reads selected messages from Mosquitto and republishes them as Home Assistant updates. | [Synthetic transform](../examples/mqtt-bridge/bridge-transform.md), [health data flow](../docs/runbooks/health-data.md) | [Bridge overlay](../examples/mqtt-bridge/transform.compose.yaml) |
| Health Auto Export | Sends selected exports to the lab for processing. | [Health data flow](../docs/runbooks/health-data.md) | [Client setup profile](../examples/health-ingestion/health-auto-export.md) |
| Health data workflows | Collect and process health events, store selected records, and make them available for private dashboards and alerts. | [Synthetic ingestion](../examples/health-ingestion/README.md), [health data flow](../docs/runbooks/health-data.md) | [n8n workflow](../examples/health-ingestion/workflow.json) |
| PostgreSQL | Stores structured data used by applications and dashboards. | [Energy dashboard example](../examples/energy-dashboard/README.md) | [Compose](../examples/energy-dashboard/compose.yaml) |
| TimescaleDB | Holds time-series readings in PostgreSQL tables split by time. | [TimescaleDB configuration](../examples/energy-dashboard/timescale.md) | [TimescaleDB overlay](../examples/energy-dashboard/timescale.compose.yaml) |
| pgAdmin 4 | Lets me inspect PostgreSQL objects and query results in a database administration interface. | [pgAdmin example](../examples/pgadmin/README.md), [read-only query check](../docs/runbooks/service-operations.md#pgadmin-4) | [Server definition](../examples/pgadmin/servers.json) |
| Grafana | Queries stored readings, logs, and host metrics for energy, health, and operations dashboards. | [Energy dashboard](../examples/energy-dashboard/README.md), [log example](../examples/observability/README.md), [host metrics](../examples/storage-metrics/README.md) | [Data source settings](../examples/energy-dashboard/provisioning/datasources/readings.yaml) |

## Reading, notes and personal apps

| Service | What I use it for | Guide or example | Reusable configuration |
| --- | --- | --- | --- |
| FreshRSS | Aggregates subscriptions so I can read updates from different sources in one place. | [FreshRSS notes](freshrss.md), [Compose example](../examples/freshrss/README.md) | [Compose](../examples/freshrss/compose.yaml) |
| RSSHub | Turns selected sources into feeds for FreshRSS. It uses Redis as a cache. | [RSSHub and Redis example](../examples/rsshub/README.md), [feed to saved article](../docs/runbooks/personal-apps.md#from-feed-to-saved-article) | [Compose with Redis](../examples/rsshub/compose.yaml) |
| Readability service | Extracts the main article text when a feed only provides a summary. | [Readability example](../examples/readability/README.md), [article extraction checks](../docs/runbooks/personal-apps.md#from-feed-to-saved-article) | [Compose](../examples/readability/compose.yaml) |
| Readeck | Saves readable copies of articles and keeps links to books and PDFs that I want to read later. | [Compose example](../examples/readeck/README.md), [reading workflow](../docs/runbooks/personal-apps.md#karakeep-and-readeck) | [Compose base](../examples/readeck/base.compose.yaml) |
| Karakeep | Saves bookmarks and their captured content. A browser retrieves pages, and Meilisearch indexes the library. | [Compose example](../examples/karakeep/README.md), [personal apps](../docs/runbooks/personal-apps.md) | [Compose](../examples/karakeep/compose.yaml) |
| CouchDB | Stores and synchronizes documents for Obsidian LiveSync. | [Compose example](../examples/couchdb/README.md) | [Compose](../examples/couchdb/compose.yaml) |
| changedetection.io | Tracks changes to prices and availability on selected pages. | [Price watch example](../examples/price-watch/README.md) | [Compose](../examples/price-watch/compose.yaml) |
| Price relay | Decides which observed price changes merit an alert. | [Sample relay configuration](../examples/price-relay/README.md), [price relay runbook](../docs/runbooks/personal-apps.md#price-watch-with-changedetectionio) | [Sample threshold rules](../examples/price-relay/policy.json) |
| Gramps Web | Holds the family tree. A background worker handles longer jobs with Valkey. | [Tree restore example](../examples/gramps-web/README.md), [genealogy runbook](../docs/runbooks/personal-apps.md#family-tree-with-gramps-web) | [Compose](../examples/gramps-web/compose.yaml) |

## Workflows and development

| Service | What I use it for | Guide or example | Reusable configuration |
| --- | --- | --- | --- |
| n8n | Connects events to workloads such as storing readings and saving selected articles from FreshRSS. | [Workflow example](../examples/workflow/README.md) | [Importable workflow](../examples/workflow/reading.json) |
| LiteLLM | Gives workflows a common API for selected language model services. Redis supports the gateway. | [Isolated model gateway example](../examples/litellm/README.md), [model gateway runbook](../docs/runbooks/service-operations.md#litellm) | [Gateway configuration](../examples/litellm/config.yaml) |
| Forgejo | Hosts Git repositories and records changes I can review and roll back. | [Compose example](../examples/forgejo/README.md) | [Compose](../examples/forgejo/compose.yaml) |
| Semaphore UI | Runs reviewed maintenance jobs, such as checking service status or applying prepared configuration. | [Semaphore example](../examples/semaphore-ui/README.md), [maintenance jobs](../docs/runbooks/service-operations.md#semaphore-ui) | [Compose](../examples/semaphore-ui/compose.yaml) |
| Portainer CE | Inspects container status and logs, and provides controlled restart operations. Portainer agents connect managed environments. | [Portainer example](../examples/portainer/README.md), [container maintenance](../docs/runbooks/service-operations.md#proxmox-and-portainer) | [Compose](../examples/portainer/compose.yaml) |
| Terraform | Records my Proxmox container definitions so I can review guest changes before I apply them. | [Mocked guest plan](../examples/infrastructure-as-code/README.md#check-a-guest-plan-without-proxmox) | [Guest definition](../examples/infrastructure-as-code/main.tf) |
| Ansible | Configures the Proxmox host, guests and services from playbooks. I can repeat the same steps when I rebuild a service. | [Local playbook](../examples/infrastructure-as-code/README.md#apply-a-local-configuration-twice) | [Playbook](../examples/infrastructure-as-code/configure.yml) |
| Renovate | Opens dependency update pull requests for service images and other pinned software. I use release-age and validation checks before updates move forward. | [Update rules](../examples/infrastructure-as-code/README.md#validate-update-rules), [quarantine runbook](../docs/runbooks/dependency-updates.md) | [Renovate settings](../examples/infrastructure-as-code/renovate.example.json), [digest replay](../examples/infrastructure-as-code/quarantine.py) |
| GitHub Actions self-hosted runner | Runs repository validation and selected dependency jobs in a disposable Proxmox guest. | [Runner setup](../examples/ci-runner/README.md), [CI in the homelab](../docs/ci-and-website.md#run-ci-in-the-homelab) | [Registration request](../examples/ci-runner/jit-request.example.json), [manual runner check](../examples/ci-runner/runner-check.example.yml) |
| Website builder | Builds Astro from site code and approved inputs, deploys to Cloudflare, and verifies the live revision. | [Site build example](../examples/site-publishing/README.md), [website deployment](../docs/ci-and-website.md#build-and-deploy-the-website) | [Deployment settings](../examples/site-publishing/wrangler.toml) |
| Website data publisher | Sends selected public data to the site's generated-data branch or Cloudflare KV. | [Project synthetic data](../examples/site-publishing/README.md#prepare-inputs-and-build), [website inputs](../docs/ci-and-website.md#build-and-deploy-the-website) | [Public input rules](../examples/site-publishing/public-inputs.jq) |

## Monitoring and recovery

| Service or tool | What I use it for | Guide or example | Reusable configuration |
| --- | --- | --- | --- |
| Uptime Kuma | Checks whether endpoints respond and records service availability. | [Uptime check example](../examples/uptime-monitor/README.md) | [Compose](../examples/uptime-monitor/compose.yaml) |
| Beszel | Collects system and container resource metrics from agents and displays them in a central view. | [Beszel example](../examples/beszel/README.md), [resource monitoring](../docs/runbooks/service-operations.md#beszel-and-glances) | [Hub and agent Compose](../examples/beszel/compose.yaml) |
| Glances | Shows current system resource use when I need to inspect a machine. | [Glances example](../examples/glances/README.md), [resource monitoring](../docs/runbooks/service-operations.md#beszel-and-glances) | [Compose](../examples/glances/compose.yaml) |
| Grafana Alloy | Collects logs for Loki and host storage metrics for VictoriaMetrics. | [Log example](../examples/observability/README.md), [metrics example](../examples/storage-metrics/README.md) | [Collector Compose](../examples/observability/compose.yaml) |
| Loki | Stores logs so I can search across services and diagnose failures in Grafana. | [Log pipeline example](../examples/observability/README.md) | [Log store Compose](../examples/observability/compose.yaml) |
| VictoriaMetrics | Stores short-lived Proxmox host metrics for storage troubleshooting in Grafana. | [Host metrics example](../examples/storage-metrics/README.md), [storage headroom](../docs/runbooks/service-operations.md#check-proxmox-storage-headroom) | [Metrics Compose](../examples/storage-metrics/compose.yaml) |
| Proxmox Backup Server | Keeps guest backups so I can recover a whole system when needed. | [Datastore setup](../examples/proxmox-backup-server/README.md), [guest restore guide](../docs/backups.md#rehearse-a-guest-restore) | [Datastore setup](../examples/proxmox-backup-server/create-datastore.sh) |
| Restic | Makes encrypted copies of application files for recovery into fresh storage. | [Restic example](../examples/restic-backup/README.md) | [Backup Compose](../examples/restic-backup/compose.yaml) |
| WAL-G | Archives PostgreSQL write-ahead logs to support point-in-time recovery. | [WAL-G example](../examples/wal-g/README.md), [PostgreSQL recovery](../docs/backups.md#recover-postgresql-to-a-point-in-time) | [Recovery Compose](../examples/wal-g/compose.yaml) |
<!-- service-catalogue:end -->

The [personal apps guide](../docs/runbooks/personal-apps.md) explains how feed reading, saving articles and searching bookmarks fit together. The Readeck and Karakeep examples stand on their own.

Pick a [deployable example](../examples/README.md) to try a service or explore the [logical topology](../reference/topology.yaml) for role names and sample addresses.
