-- Generic schema layout for geophysical applications. Extend or replace per app.
--   raw      : data as ingested, untouched
--   geo      : cleaned, geo-referenced entities (stations, events, surveys, ...)
--   results  : derived outputs of the processing / modelling pipelines

CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS geo;
CREATE SCHEMA IF NOT EXISTS results;

-- Recording stations / sensors / wells / gauges (anything with a fixed location)
CREATE TABLE IF NOT EXISTS geo.station (
  station_id   BIGSERIAL PRIMARY KEY,
  network      TEXT NOT NULL,
  code         TEXT NOT NULL,
  name         TEXT,
  geom         geometry(PointZ, 4326) NOT NULL,  -- lon, lat, elevation (m)
  start_time   TIMESTAMPTZ,
  end_time     TIMESTAMPTZ,
  metadata     JSONB NOT NULL DEFAULT '{}'::jsonb,
  UNIQUE (network, code)
);
CREATE INDEX IF NOT EXISTS station_geom_gix ON geo.station USING GIST (geom);

-- Point-like events (earthquakes, microseismic events, shots, ...)
CREATE TABLE IF NOT EXISTS geo.event (
  event_id     BIGSERIAL PRIMARY KEY,
  origin_time  TIMESTAMPTZ NOT NULL,
  geom         geometry(PointZ, 4326) NOT NULL,  -- lon, lat, depth stored as negative elevation (m)
  magnitude    DOUBLE PRECISION,
  magnitude_type TEXT,
  source       TEXT,
  metadata     JSONB NOT NULL DEFAULT '{}'::jsonb
);
CREATE INDEX IF NOT EXISTS event_geom_gix ON geo.event USING GIST (geom);
CREATE INDEX IF NOT EXISTS event_time_ix ON geo.event (origin_time);

-- Survey / study-area footprints (polygons)
CREATE TABLE IF NOT EXISTS geo.survey_area (
  survey_id    BIGSERIAL PRIMARY KEY,
  name         TEXT NOT NULL UNIQUE,
  survey_type  TEXT,
  geom         geometry(MultiPolygon, 4326) NOT NULL,
  metadata     JSONB NOT NULL DEFAULT '{}'::jsonb
);
CREATE INDEX IF NOT EXISTS survey_area_geom_gix ON geo.survey_area USING GIST (geom);

-- Lines: seismic profiles, well trajectories, faults, ...
CREATE TABLE IF NOT EXISTS geo.line_feature (
  line_id      BIGSERIAL PRIMARY KEY,
  name         TEXT NOT NULL,
  feature_type TEXT,
  geom         geometry(LineStringZ, 4326) NOT NULL,
  metadata     JSONB NOT NULL DEFAULT '{}'::jsonb
);
CREATE INDEX IF NOT EXISTS line_feature_geom_gix ON geo.line_feature USING GIST (geom);
