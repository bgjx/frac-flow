"""Enforce the one-way dependency direction between sub-packages (D-025)."""

import ast
from pathlib import Path

import pytest

import fracflow

SRC = Path(fracflow.__file__).parent

# A module may import its own layer or a lower one, never a higher one.
LAYER = {
    "units": 0,
    "errors": 0,
    "random": 0,
    "config": 0,
    "grid": 1,
    "geology": 2,
    "fluids": 2,
    "wells": 2,
    "simulation": 3,
    "analysis": 4,
    "ensemble": 4,
    "io": 5,
    "visualization": 5,
    "db": 5,
}
# Nothing below the leaf layer may import these, even though same-layer imports are fine.
LEAVES = {"io", "visualization", "db"}


def _top_level(path: Path) -> str:
    relative = path.relative_to(SRC)
    return relative.parts[0].removesuffix(".py")


def _imported_fracflow_parts(path: Path) -> set[str]:
    imported: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module]
        else:
            continue
        for name in names:
            parts = name.split(".")
            if parts[0] == "fracflow" and len(parts) > 1:
                imported.add(parts[1])
    return imported


def _modules():
    return sorted(
        path
        for path in SRC.rglob("*.py")
        if path.name != "__init__.py" or path.parent != SRC
    )


def test_every_top_level_module_has_a_layer():
    names = {
        p.stem
        for p in SRC.iterdir()
        if (p.suffix == ".py" or p.is_dir()) and p.name != "__pycache__"
    } - {"__init__"}
    assert names <= set(LAYER), f"unassigned layers: {sorted(names - set(LAYER))}"


@pytest.mark.parametrize("path", _modules(), ids=lambda p: str(p.relative_to(SRC)))
def test_no_upward_imports(path):
    own = _top_level(path)
    for target in _imported_fracflow_parts(path):
        assert target in LAYER, f"{path.name} imports unknown fracflow.{target}"
        assert LAYER[target] <= LAYER[own], (
            f"{path.relative_to(SRC)} (layer {LAYER[own]}) imports "
            f"fracflow.{target} (layer {LAYER[target]})"
        )
        if own not in LEAVES:
            assert target not in LEAVES, f"core module imports leaf layer {target}"
