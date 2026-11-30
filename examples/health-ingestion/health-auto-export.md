# Set up a Health Auto Export destination

Health Auto Export sends records from an iPhone or iPad to a receiver. These sample values describe the device settings for two ways to connect. Replace the addresses and credentials with values you control when you set up your own private receiver.

The [server example](README.md) accepts normalized synthetic records. Health Auto Export sends its native JSON shape. An adapter on your receiver must select and normalize the fields before the ingestion step. Keep that mapping and any device exports private.

## REST API over HTTPS

Open **Export**, then **Automated**, then **New Automation**. Leave the automation disabled until the receiver is set up and you intend to run an export.

| Setting | Sample value |
| --- | --- |
| Automation Type | REST API |
| URL | `https://health-gateway.example.test/webhook/health-export` |
| HTTP Headers | Set `X-Export-Key` to a key from your receiver. Keep the value on your device and receiver. |
| Export Format | JSON |
| Export Version | Version 2. Match the version your adapter accepts. |
| Data Type | Health Metrics. Choose the smallest set your adapter needs. |

The app sends an HTTP POST. Match the header name and value to your receiver. The sample domain is for documentation. The device must be able to reach your own receiver and trust its HTTPS certificate. [Health Auto Export REST API guide](https://help.healthyapps.dev/en/health-auto-export/automations/rest-api).

## MQTT over a private connection

Create a separate automation for the broker. Use an authenticated connection over a protected private network.

| Setting | Sample value |
| --- | --- |
| Automation Type | MQTT |
| Host | `mqtt.example.test` |
| Port | `1883`, the app guide's default. Match your private broker listener. |
| Topic | `lab/fixture/health-export` |
| Client ID | `sample-health-exporter` |
| Username and Password | Supply credentials for an account allowed to write only to the chosen topic. |
| Export Version | Version 2. Match the version your subscriber accepts. |
| Data Type | Health Metrics. Choose the smallest set your subscriber needs. |

The app publishes JSON. Configure the subscriber with the same topic, including capitalization. The connection must be protected before you send real data. Use the [MQTT bridge example](../mqtt-bridge/README.md) to rehearse broker forwarding with synthetic messages. [Health Auto Export MQTT guide](https://help.healthyapps.dev/en/health-auto-export/automations/mqtt).

## Device checks

The server and broker examples use synthetic senders. Device reachability, Health permissions, export formatting, and background delivery require a client test. iOS can delay background work, and Health data is unavailable to the export while the device is locked. Compare device activity and receiver counts when you test a private setup.
