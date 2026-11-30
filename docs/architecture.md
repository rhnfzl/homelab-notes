# Architecture

I use Proxmox to run home automation, data collection, and self-hosted apps under separate guest roles. A guest is a virtual machine or system container. It gives me a unit I can start, back up, or recover on its own.

## What runs where

| Area | Responsibility |
| --- | --- |
| [Home automation](../catalogue/README.md#home-automation-energy-and-health) | Home Assistant integrates devices. n8n runs workflows, and MQTT carries events between services. |
| [Application workloads](../catalogue/README.md#reading-notes-and-personal-apps) | Docker Compose groups app configuration. I run reading, genealogy, price tracking, and development tools in this layer. |
| Data | Services use their own stores, including PostgreSQL and CouchDB. The health data path has its own bridge and rules. |
| [Telemetry and observability](#host-metrics-and-logs) | Grafana reads energy data, logs, and host metrics. Uptime Kuma checks endpoints and Beszel tracks host health. |
| [Network and platform](../catalogue/README.md#platform-network-and-access) | DNS, reverse proxy, tunnel, and remote access tools each handle a different part of the request path. |
| [Workflows and publishing](../catalogue/README.md#workflows-and-development) | A disposable CI runner executes repository checks. A separate guest builds and deploys the website. |
| [Monitoring and recovery](../catalogue/README.md#monitoring-and-recovery) | Guest backups and separate service-data copies cover different failure cases. |

A role describes what something does. Several roles can share a guest, and guests can share physical storage. See the [service catalogue](../catalogue/README.md) for more detail.

See the [hardware inventory](hardware.md) for the physical equipment behind these roles and the [rebuild order](rebuild-order.md) for their dependencies.

The [CI and website guide](ci-and-website.md) follows both jobs and explains how I confirm a release reached the live site.

## From a device to a dashboard

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="diagrams/energy-flow-dark.png">
  <img src="diagrams/energy-flow-light.png" alt="Home Assistant sends events to automation, which writes selected readings to the database. Grafana sends read-only queries and charts the returned rows." width="720">
</picture>

Home Assistant receives device state. Automation chooses the readings worth storing and writes them to the telemetry database. Grafana has read-only access to the data it needs. Keeping chart queries separate from collection lets me change a panel without changing how readings arrive.

[Full-size energy flow](diagrams/energy-flow-light.png)

The [energy dashboard example](../examples/energy-dashboard/README.md) uses synthetic records to demonstrate the database and dashboard portion of this flow. Use the [energy dashboard runbook](runbooks/energy-dashboard.md) to check the flow one stage at a time. See the [editable energy flow](diagrams/energy-flow.excalidraw) to edit the drawing.

## Host metrics and logs

Alloy collects storage and disk pressure readings from the Proxmox host. It also reads the text file written by the storage check. VictoriaMetrics stores the metrics for short-term troubleshooting. Grafana reads them alongside the existing Loki logs.

The storage check records when it last read the pool. Grafana can hide an expired result even if Alloy continues to scrape the file. This keeps an old reading from looking current. See the [storage metrics exercise](../examples/storage-metrics/README.md) and the [storage headroom runbook](runbooks/service-operations.md#check-proxmox-storage-headroom).

## Network zones

| Example zone | What belongs there | What crosses the boundary |
| --- | --- | --- |
| Device | Home devices | Home Assistant gets the connections its integrations need. |
| Services | Applications and data stores | Automation writes readings. Grafana can read the data its dashboards need. |
| Management | Guest administration and backup controls | Operators manage the host and recover guests from here. |

Guest isolation helps with resource allocation and recovery. Firewall rules define which connections may cross a network zone. Service accounts limit what an application can do after it connects.

The [example topology](../reference/topology.yaml) records logical roles and relationships with documentation addresses. It is a reference model for this guide.

The [network paths runbook](runbooks/network-paths.md) explains how to check DNS, proxying, and remote access one step at a time.

## Recovering a service

A service-data restore recovers application state. A guest restore recovers the guest and its included disks. I check which data is covered by each backup and use an isolated guest to rehearse recovery. The [backup guide](backups.md) has the walkthrough.
