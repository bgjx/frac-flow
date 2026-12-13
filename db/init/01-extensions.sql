-- Runs once, on first initialisation of the data volume (alphabetical order).
-- Extensions are created in the target database ($POSTGRES_DB), which is the
-- default database psql connects to during docker-entrypoint-initdb.d.

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_raster;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS btree_gist;
