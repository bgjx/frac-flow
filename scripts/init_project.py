"""Rename the template for a new app.

Usage: python3 scripts/init_project.py <project-name> <package_name>
Example: python3 scripts/init_project.py my-app my_app

Replaces the template's project/package names in text files, renames
src/geoapp, and leaves uv.lock to be refreshed with `uv lock`.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD_PROJECT = "computational-geophysics-template"
OLD_PACKAGE = "geoapp"
SKIP_DIRS = {".git", ".venv", "data", "results", "node_modules", "__pycache__"}
SKIP_FILES = {"uv.lock", "init_project.py"}
SUFFIXES = {
    ".py",
    ".toml",
    ".md",
    ".rst",
    ".yml",
    ".yaml",
    ".json",
    ".sh",
    ".sql",
    ".ini",
}
NAMES = {"justfile", "Dockerfile", ".env.example"}


def iter_text_files():
    for path in ROOT.rglob("*"):
        rel_parts = path.relative_to(ROOT).parts
        if not path.is_file() or SKIP_DIRS & set(rel_parts):
            continue
        if path.name in SKIP_FILES:
            continue
        if path.suffix in SUFFIXES or path.name in NAMES:
            yield path


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    project, package = sys.argv[1:]
    if not re.fullmatch(r"[a-z][a-z0-9-]*", project):
        print("project name must be lowercase letters, digits and dashes")
        return 1
    if not re.fullmatch(r"[a-z_][a-z0-9_]*", package):
        print("package name must be a valid lowercase Python identifier")
        return 1

    for path in iter_text_files():
        text = path.read_text(encoding="utf-8")
        new = text.replace(OLD_PROJECT, project).replace(OLD_PACKAGE, package)
        if new != text:
            path.write_text(new, encoding="utf-8")
            print(f"updated {path.relative_to(ROOT)}")

    old_dir = ROOT / "src" / OLD_PACKAGE
    if old_dir.is_dir():
        old_dir.rename(ROOT / "src" / package)
        print(f"renamed src/{OLD_PACKAGE} -> src/{package}")

    print("Done. Next: `uv lock`, review README.md, and rebuild the devcontainer.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
