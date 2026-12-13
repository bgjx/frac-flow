# Task runner for the project. Install `just` on the host (https://just.systems) or use
# the devcontainer, where it is preinstalled. Run `just` to list recipes.

set dotenv-load := true

compose := "docker compose"

# list available recipes
default:
    @just --list --unsorted

# ---------------------------------------------------------------- python

# install dependencies (all extras + dev group)
setup:
    uv sync --all-extras

# lint with ruff
lint:
    uv run ruff check

# lint and apply safe fixes
fix:
    uv run ruff check --fix

# format code
fmt:
    uv run ruff format

# static type check with mypy (strict, src/fracflow)
typecheck:
    uv run mypy

# lint + formatting + types (what CI runs)
check:
    uv run ruff check
    uv run ruff format --check
    uv run mypy

# run tests (pass extra pytest args, e.g. `just test -k smoke`)
test *args:
    uv run pytest {{args}}

# run tests without the database and slow ones (the default CI selection)
test-unit *args:
    uv run pytest -m "not db and not slow" {{args}}

# run only the numerical verification tests
test-numerical *args:
    uv run pytest -m numerical {{args}}

# run only the tests that need the PostGIS database
test-db *args:
    uv run pytest -m db {{args}}

# install the git pre-commit hooks (optional; mirrors `just check`)
hooks:
    uv run pre-commit install

# start JupyterLab on :8888
lab:
    uv run jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --notebook-dir=notebooks

# build the HTML docs into docs/_build/html (warnings are errors, like CI)
docs:
    uv run sphinx-build -W --keep-going -b html docs docs/_build/html

# serve the docs on :8000 and rebuild on every change
docs-live:
    uv run sphinx-autobuild docs docs/_build/html --port 8000

# remove the built docs
docs-clean:
    rm -rf docs/_build

# run a script from scripts/ (e.g. `just run scripts/foo.py --flag`)
run script *args:
    uv run python {{script}} {{args}}

# bump the version in pyproject.toml and uv.lock (patch, minor, major; e.g. `just bump minor`)
bump part="patch":
    uv version --bump {{part}} --no-sync
    uv sync --all-extras

# remove caches and build artefacts
clean:
    rm -rf .pytest_cache .ruff_cache .coverage htmlcov build dist docs/_build
    find . -type d -name __pycache__ -not -path "./.venv/*" -prune -exec rm -rf {} +

# ---------------------------------------------------------------- docker

# build the dev image
build:
    {{compose}} build app

# start the dev container and the database
up:
    {{compose}} up -d

# stop everything (keeps the database volume)
down:
    {{compose}} down

# open a shell in the dev container
shell:
    {{compose}} exec app bash

# ---------------------------------------------------------------- database (PostGIS)

# start only the PostGIS database
db-up:
    {{compose}} up -d db

# stop only the PostGIS database
db-down:
    {{compose}} stop db

# tail database logs
db-logs:
    {{compose}} logs -f db

# interactive psql session
db-psql:
    {{compose}} exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'

# run a SQL file against the database (e.g. `just db-run db/init/02-schemas.sql`)
db-run file:
    {{compose}} exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1' < {{file}}

# dump the database to data/processed/db.dump (custom format)
db-dump:
    {{compose}} exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > data/processed/db.dump

# restore data/processed/db.dump into the database
db-restore:
    {{compose}} exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner' < data/processed/db.dump

# DESTROY the database volume and recreate it from db/init/*.sql (also recreates the app container)
db-reset:
    {{compose}} down -v
    {{compose}} up -d
