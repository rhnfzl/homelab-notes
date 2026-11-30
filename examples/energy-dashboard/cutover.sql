-- Replay fabricated events in a disposable table.
BEGIN;

CREATE TEMP TABLE cutover_input (
    event_id text PRIMARY KEY,
    recorded_at timestamptz NOT NULL,
    available_at timestamptz NOT NULL
);
INSERT INTO cutover_input VALUES
    ('event-on-time', '2025-01-01 11:55+00', '2025-01-01 11:56+00'),
    ('event-late', '2025-01-01 11:58+00', '2025-01-01 12:08+00');

CREATE TEMP TABLE cutover_output (
    event_id text PRIMARY KEY,
    recorded_at timestamptz NOT NULL
);

-- The first export closes at 12:00 before the late event is available.
INSERT INTO cutover_output
SELECT event_id, recorded_at FROM cutover_input
WHERE recorded_at < '2025-01-01 12:00+00'
  AND available_at <= '2025-01-01 12:00+00';

-- Advancing the window hides the late event even after it becomes available.
INSERT INTO cutover_output
SELECT event_id, recorded_at FROM cutover_input
WHERE recorded_at >= '2025-01-01 12:00+00'
  AND recorded_at < '2025-01-01 12:10+00'
  AND available_at <= '2025-01-01 12:10+00'
ON CONFLICT (event_id) DO NOTHING;

SELECT 'checkpoint only' AS stage, count(*) FROM cutover_output;

-- Replay a bounded overlap. The first event is already stored.
INSERT INTO cutover_output
SELECT event_id, recorded_at FROM cutover_input
WHERE recorded_at >= '2025-01-01 11:50+00'
  AND recorded_at < '2025-01-01 12:10+00'
  AND available_at <= '2025-01-01 12:10+00'
ON CONFLICT (event_id) DO NOTHING;

SELECT 'after overlap' AS stage, count(*) FROM cutover_output;
SELECT event_id FROM cutover_output ORDER BY event_id;

ROLLBACK;
