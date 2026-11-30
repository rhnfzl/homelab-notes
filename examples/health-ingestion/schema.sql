\getenv fixture_writer_password FIXTURE_WRITER_PASSWORD

CREATE ROLE fixture_ingest LOGIN PASSWORD :'fixture_writer_password';
CREATE ROLE fixture_reader NOLOGIN;
CREATE ROLE fixture_ingest_owner NOLOGIN;
CREATE SCHEMA fixture;

CREATE TABLE fixture.readings (
    event_id text PRIMARY KEY,
    recorded_at timestamptz NOT NULL,
    reading numeric NOT NULL,
    unit text NOT NULL
);

CREATE FUNCTION fixture.ingest(payload jsonb)
RETURNS TABLE (status integer, result text)
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    fields text[] := ARRAY['event_id', 'recorded_at', 'reading', 'unit'];
    fixture_time timestamptz;
    fixture_reading numeric;
    saved fixture.readings%ROWTYPE;
BEGIN
    IF jsonb_typeof(payload) IS DISTINCT FROM 'object' THEN
        RETURN QUERY SELECT 400, 'invalid';
        RETURN;
    END IF;

    IF NOT (payload ?& fields)
       OR (payload - fields) <> '{}'::jsonb
       OR jsonb_typeof(payload->'event_id') <> 'string'
       OR payload->>'event_id' !~ '^fixture-[0-9]{3}$'
       OR jsonb_typeof(payload->'recorded_at') <> 'string'
       OR payload->>'recorded_at' !~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$'
       OR NOT pg_input_is_valid(payload->>'recorded_at', 'timestamp with time zone')
       OR jsonb_typeof(payload->'reading') <> 'number'
       OR payload->>'unit' IS DISTINCT FROM 'fixture_units' THEN
        RETURN QUERY SELECT 400, 'invalid';
        RETURN;
    END IF;

    fixture_time := (payload->>'recorded_at')::timestamptz;
    fixture_reading := (payload->>'reading')::numeric;
    IF fixture_reading < 0 OR fixture_reading > 1000000 THEN
        RETURN QUERY SELECT 400, 'invalid';
        RETURN;
    END IF;

    INSERT INTO fixture.readings (event_id, recorded_at, reading, unit)
    VALUES (payload->>'event_id', fixture_time, fixture_reading, 'fixture_units')
    ON CONFLICT (event_id) DO NOTHING
    RETURNING * INTO saved;

    IF FOUND THEN
        RETURN QUERY SELECT 201, 'accepted';
        RETURN;
    END IF;

    SELECT * INTO saved FROM fixture.readings WHERE event_id = payload->>'event_id';
    IF saved.recorded_at = fixture_time AND saved.reading = fixture_reading THEN
        RETURN QUERY SELECT 200, 'duplicate';
    ELSE
        RETURN QUERY SELECT 409, 'conflict';
    END IF;
END;
$$;

REVOKE ALL ON FUNCTION fixture.ingest(jsonb) FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA fixture TO fixture_ingest_owner;
GRANT SELECT, INSERT ON fixture.readings TO fixture_ingest_owner;
ALTER FUNCTION fixture.ingest(jsonb) OWNER TO fixture_ingest_owner;
REVOKE CREATE ON SCHEMA fixture FROM fixture_ingest_owner;
GRANT USAGE ON SCHEMA fixture TO fixture_ingest, fixture_reader;
GRANT EXECUTE ON FUNCTION fixture.ingest(jsonb) TO fixture_ingest;
GRANT SELECT ON fixture.readings TO fixture_reader;
