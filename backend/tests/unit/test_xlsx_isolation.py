"""Architecture rule: xlsx reading and writing stays inside one internal module."""
from __future__ import annotations

import ast
import re
from pathlib import Path

APP = Path(__file__).resolve().parents[2] / "app"
ADAPTER = APP / "services" / "xlsx_adapter.py"
# Coordinates from the official templates. Product code must find cells dynamically.
TEMPLATE_COORDINATES = re.compile(r"[\"'](?:G(?:5|6|7|8|9|11|13|15)|H(?:5|6|8|9))[\"':]")


def imports_of(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


def test_adapter_exists_and_uses_openpyxl():
    assert "openpyxl" in imports_of(ADAPTER)


def test_openpyxl_is_imported_only_by_the_adapter():
    offenders = [
        str(path.relative_to(APP))
        for path in APP.rglob("*.py")
        if path != ADAPTER and "openpyxl" in path.read_text(encoding="utf-8")
    ]
    assert offenders == []


def test_adapter_interface_exposes_no_openpyxl_objects():
    tree = ast.parse(ADAPTER.read_text(encoding="utf-8"))
    public = [n for n in tree.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")]
    assert public
    for function in public:
        annotations = [a.annotation for a in function.args.args if a.annotation] + [function.returns]
        for annotation in filter(None, annotations):
            names = {node.id for node in ast.walk(annotation) if isinstance(node, ast.Name)}
            assert not names & {"Workbook", "Worksheet", "Cell", "MergedCell", "openpyxl"}


def test_product_code_contains_no_template_coordinates():
    offenders = [
        str(path.relative_to(APP))
        for path in APP.rglob("*.py")
        if TEMPLATE_COORDINATES.search(path.read_text(encoding="utf-8"))
    ]
    assert offenders == []
