\getenv reader_password FIXTURE_READER_PASSWORD
CREATE ROLE report_reader LOGIN PASSWORD :'reader_password';
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE TABLE public.sample_readings (name text PRIMARY KEY, reading integer NOT NULL);
INSERT INTO public.sample_readings VALUES ('fixture-a', 12), ('fixture-b', 34);
GRANT SELECT ON public.sample_readings TO report_reader;
