# Check a missing energy reading

I check the sensor, then the collector, then the database and dashboard. When one step has data that the next step lacks, I know where to investigate.

| Step | What to compare | If it differs |
| --- | --- | --- |
| Sensor in Home Assistant | Latest reading, timestamp, and unit | Check whether the integration reports an unavailable sensor. |
| Automation layer | Time of the last successful run and the reading it received | Check the input source and the collector run before replaying anything. |
| Time-series database | Timestamp and value of the latest row through a read-only account | Check the writer's logs and database connectivity. |
| Grafana | Dashboard time range, time zone, and query | Check that filters include the same reading and that its unit matches the panel. |

Write down the time range and use the same window at each step. An absent reading is different from a reading of zero. Check the source before calculating totals or adding a missing value.

## Heating readings from ebusd

When a heating reading stops updating, compare the last valid reading from ebusd with the value and timestamp shown by Home Assistant. A fresh ebusd update with an old Home Assistant state points to the handoff. An old reading in both places means I start at the collector.

## Practice on sample data

The [energy dashboard example](../../examples/energy-dashboard/README.md) shows the last two steps with a fixed day of generated readings. It has no sensor or collector. In Grafana, change the time range away from January 15, 2025 UTC. The panel should be empty. Return to the sample day before checking the database.

From the example directory, run a read-only query using the same database role as Grafana.

```sh
docker compose exec -T database sh -c '
  export PGPASSWORD="$READINGS_VIEWER_PASSWORD"
  psql -h database -U dashboard_reader -d energy_demo -At -c \
    "SELECT count(*), min(recorded_at), max(recorded_at) FROM telemetry.readings"
'
```

Expect 144 rows on the sample day. The test confirms that data exists even when the dashboard's time filter hides it. The first two steps in the table describe the real troubleshooting order. Test those separately against your own sensor and collector.
