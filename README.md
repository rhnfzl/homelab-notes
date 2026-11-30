# Homelab

How I run my Proxmox homelab, from home automation and energy monitoring to backups and self-hosted services. Includes diagrams, runbooks, and examples you can adapt.

[![MIT license](https://img.shields.io/badge/License-MIT-39733C)](LICENSE)

## Start here

| I want to | Start with |
| --- | --- |
| See what runs here | [Architecture](docs/architecture.md) and [hardware](docs/hardware.md) |
| Try one service | [FreshRSS](examples/freshrss/README.md) or the [full example index](examples/README.md) |
| Rebuild and operate it | [Rebuild order](docs/rebuild-order.md) and [operations](docs/operations.md) |

## How the lab fits together

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/lab-overview-dark.png">
  <img src="docs/diagrams/lab-overview-light.png" alt="Proxmox guest roles. Home devices feed Home Assistant and energy dashboards. People use hosted apps, which send logs to lab operations." width="760">
</picture>

Home devices send state to Home Assistant. Selected readings reach Grafana. People use the hosted apps, and the operations tools collect service logs. [Full-size overview](docs/diagrams/lab-overview-light.png)

Start with [home automation and data](catalogue/README.md#home-automation-energy-and-health), [self-hosted apps](catalogue/README.md#reading-notes-and-personal-apps), or [monitoring and recovery](catalogue/README.md#monitoring-and-recovery).

The diagrams show roles and data flows. Example addresses, paths, and settings are synthetic. See the [editable overview](docs/diagrams/lab-overview.excalidraw) and [export steps](docs/diagrams/README.md).

## Tech stack

I run these tools across Proxmox guests. Each row leads to the part of the lab it supports. The [service catalogue](catalogue/README.md) covers all the documented services.

| Layer | What I use | Where to look |
| --- | --- | --- |
| Compute | <a href="https://www.proxmox.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="https://www.proxmox.com/images/proxmox/logos/mediakit-proxmox-server-solutions-logos-dark.svg"><img src="https://www.proxmox.com/images/proxmox/logos/mediakit-proxmox-server-solutions-logos-light.svg" width="98" alt=""></picture> Proxmox VE</a>, Docker Compose | [Guests and roles](docs/architecture.md), [hardware](docs/hardware.md) |
| Home and workflows | <img src="https://media.githubusercontent.com/media/OpenHomeFoundation/brand-assets/5fa4cf7f50cc34966531d6b8eb60f3619eb60314/home-assistant/logo/screen/logomark/HA-logomark-color.png" width="24" alt=""> Home Assistant, <img src="https://guidelines.n8n.design/downloads/logo/symbol/n8n-symbol-accent.svg" width="24" alt=""> n8n, Mosquitto | [Automation and data](catalogue/README.md#home-automation-energy-and-health) |
| Data and monitoring | PostgreSQL, TimescaleDB, Grafana, Alloy, Loki, VictoriaMetrics | [From a device to a dashboard](docs/architecture.md#from-a-device-to-a-dashboard), [host metrics](docs/architecture.md#host-metrics-and-logs) |
| Network access | AdGuard Home, Unbound, NGINX Proxy Manager, Cloudflare Tunnel, Tailscale | [Network and access](catalogue/README.md#platform-network-and-access) |
| Reading and personal apps | FreshRSS, Readeck, Karakeep, CouchDB, changedetection.io, Gramps Web | [Reading and personal apps](catalogue/README.md#reading-notes-and-personal-apps) |
| Infrastructure and updates | Terraform, Ansible, <img src="https://docs.renovatebot.com/assets/images/logo.png" width="24" alt=""> Renovate | [Infrastructure as code](docs/infrastructure-as-code.md), [dependency quarantine](docs/runbooks/dependency-updates.md) |
| Recovery | Proxmox Backup Server, Restic, WAL-G | [Backup coverage](docs/backups.md#choose-a-recovery-path), [tested rebuild](examples/rebuild-rehearsal/README.md) |

Service marks identify the software used here and belong to their owners. See the [logo sources](CONTRIBUTING.md#service-marks).

## Find your way around

- [Catalogue](catalogue/README.md) explains what I use each service for and links to its guide and configuration.
- [Examples](examples/README.md) contains standalone deployments and synthetic checks.
- [Guides](docs/operations.md) follows changes through testing, deployment, and recovery. See [CI and website publishing](docs/ci-and-website.md) for the delivery paths.
- [Reference](reference/services.json) holds the reviewed service model. The [logical topology](reference/topology.yaml) uses example roles and addresses.
