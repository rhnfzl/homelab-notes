# Follow a health export to the dashboard

I use Health Auto Export to collect data I want to keep and chart at home. It sends exports over HTTP or MQTT, depending on the feed. Mosquitto routes MQTT messages to consumers. The MQTT bridge prepares selected readings for Home Assistant. n8n handles ingestion workflows and writes selected records to PostgreSQL with TimescaleDB. Grafana queries stored readings.

## Find a missing update

Use one time window and one feed for all the checks. A successful request only tells you the receiver accepted it. Check the workflow and the writing stage before assuming the data is present.

| Where | What to check |
| --- | --- |
| Exporter | Check whether an export ran for the period and whether the next endpoint received it. Record the time and result. |
| Mosquitto and MQTT bridge | On MQTT feeds, check whether the broker received the message. If Home Assistant uses the feed, check for the bridge update. |
| n8n | Check the workflow result for the same time window. Separate accepted input, filtered input, and write errors. |
| PostgreSQL | With a read-only role, check the latest stored timestamp and the row count for the period. |
| Grafana | Check the data source, dashboard time range, time zone, and panel filters. |
| Home Assistant | For a feed used by an automation, check when its entity or event last updated. Verify the automation received the expected input. |

Review counts, timestamps, and error categories first. Workflow execution details and notification logs can contain the full health payload. Keep exports, sample records from real feeds, and dashboard screenshots in private storage.

An event can become available after an export has already advanced its time window. Compare timestamps that exist on the device with those in the received payload. If the payload never contained the missing event, start at the export window.

Where the exporter supports it, replay a bounded overlap and keep a stable event key so a repeated export stores one copy. Choose the window from observed export delays and check for events outside it. The [late-event example](../../examples/energy-dashboard/README.md#replay-a-late-event) shows the difference with synthetic rows.

## Rehearse with synthetic data

1. Create a test database with an expendable event table and a separate read-only role.
2. Configure a disposable workflow to accept the fixture below. Keep the test gateway and database outside the live paths.
3. Send three events with different `event_id` values. Use one synthetic time window for the database query and chart.
4. Send the first event again. If the rehearsal uses an idempotent insert keyed by `event_id`, expect three stored rows.
5. Restore the fixture database into a second instance. Check that the read-only role finds the same rows.

```json
{
  "event_id": "fixture-001",
  "recorded_at": "2025-01-15T12:00:00Z",
  "reading": 42,
  "unit": "fixture_units"
}
```

This fixture has its own schema and contains no health measurements. The [MQTT transform](../../examples/mqtt-bridge/bridge-transform.md), [n8n CLI workflow](../../examples/workflow/README.md), and [energy dashboard example](../../examples/energy-dashboard/README.md) let you practice the message, workflow, and chart stages separately. I did not connect the live mobile client for this edition.

The [synthetic webhook exercise](../../examples/health-ingestion/README.md) tests normalized events through n8n and PostgreSQL. The [client setup profile](../../examples/health-ingestion/health-auto-export.md) describes the native export connection separately.
