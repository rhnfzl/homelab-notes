\set ON_ERROR_STOP on
\getenv viewer_password READINGS_VIEWER_PASSWORD

BEGIN;
CREATE SCHEMA telemetry;
CREATE TABLE telemetry.readings (
    recorded_at timestamptz PRIMARY KEY,
    power_watts integer NOT NULL CHECK (power_watts >= 0)
);

INSERT INTO telemetry.readings (recorded_at, power_watts)
SELECT
    make_timestamptz(2025, 1, 15, 0, 0, 0, 'UTC') + sample * INTERVAL '10 minutes',
    95 + (sample * 17 % 53)
        + CASE WHEN sample BETWEEN 39 AND 53 THEN 460 ELSE 0 END
        + CASE WHEN sample BETWEEN 102 AND 117 THEN 740 ELSE 0 END
FROM generate_series(0, 143) AS samples(sample);

CREATE ROLE dashboard_reader LOGIN PASSWORD :'viewer_password';
REVOKE CONNECT ON DATABASE energy_demo FROM PUBLIC;
GRANT CONNECT ON DATABASE energy_demo TO dashboard_reader;
GRANT USAGE ON SCHEMA telemetry TO dashboard_reader;
GRANT SELECT ON telemetry.readings TO dashboard_reader;
COMMIT;
