# mcr.microsoft.com/devcontainers/python already ships a non-root "vscode" user with zsh + oh-my-zsh
FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# base image ships an unusable dl.yarnpkg.com apt source (missing GPG key); drop it before updating
RUN rm -f /etc/apt/sources.list.d/yarn.list /etc/apt/sources.list.d/*yarn*.list

# PGDG repo so psql/pg_dump match the PostGIS server major version (Debian bookworm only ships 15)
RUN install -d /usr/share/postgresql-common/pgdg \
    && curl -fsSL -o /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc https://www.postgresql.org/media/keys/ACCC4CF8.asc \
    && echo "deb [signed-by=/usr/share/postgresql-common/pgdg/apt.postgresql.org.asc] https://apt.postgresql.org/pub/repos/apt bookworm-pgdg main" \
        > /etc/apt/sources.list.d/pgdg.list

# build-essential/gfortran cover platforms where numpy/scipy/obspy fall back to source builds
# gdal-bin/proj-bin give CLI tools (ogr2ogr, gdalinfo, projinfo); libgdal/libproj/libgeos-dev cover source builds of rasterio/pyproj/shapely
# cache mount keeps downloaded .debs across rebuilds instead of re-fetching every time
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    apt-get update && export DEBIAN_FRONTEND=noninteractive \
    && apt-get -y install --no-install-recommends \
        build-essential gfortran \
        gdal-bin libgdal-dev proj-bin libproj-dev libgeos-dev \
        postgresql-client-17

# vendor uv from its official image instead of piping an install script through shell
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

# just (task runner) is published on PyPI as rust-just; install it system-wide through uv
RUN UV_TOOL_DIR=/opt/uv-tools UV_TOOL_BIN_DIR=/usr/local/bin uv tool install rust-just
