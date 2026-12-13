#!/bin/bash
set -euo pipefail

# zsh/oh-my-zsh already ship in the base image; installs every optional extra plus the dev group
uv sync --all-extras
