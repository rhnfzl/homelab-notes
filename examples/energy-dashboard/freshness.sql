-- Synthetic UTC timestamps. Compare each expected stream with its own age budget.
WITH
    check_time AS (SELECT TIMESTAMPTZ '2025-01-01 12:00+00' AS observed_at),
    expected(stream, max_age) AS (
        VALUES ('energy', INTERVAL '20 minutes'),
               ('heating', INTERVAL '20 minutes'),
               ('weather', INTERVAL '2 hours')
    ),
    readings(stream, recorded_at) AS (
        VALUES ('energy', TIMESTAMPTZ '2025-01-01 11:50+00'),
               ('heating', TIMESTAMPTZ '2025-01-01 10:30+00')
    ),
    latest AS (
        SELECT stream, max(recorded_at) AS recorded_at
        FROM readings
        GROUP BY stream
    )
SELECT expected.stream,
       CASE
           WHEN latest.recorded_at IS NULL THEN 'missing'
           WHEN latest.recorded_at > observed_at THEN 'future timestamp'
           WHEN observed_at - latest.recorded_at > max_age THEN 'stale'
           ELSE 'fresh'
       END AS result
FROM expected
CROSS JOIN check_time
LEFT JOIN latest USING (stream)
ORDER BY expected.stream;
