CREATE EXTENSION IF NOT EXISTS timescaledb;

SELECT create_hypertable(
    'telemetry.readings', by_range('recorded_at'), migrate_data => true
);
