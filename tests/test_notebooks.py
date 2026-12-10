"""Checks that the lab notebooks are valid and that the README index matches them.

The labs themselves are never executed here: they deliberately load the CPU,
fill the disk and restart systemd units.
"""
import re
from pathlib import Path

import nbformat
import pytest

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = sorted(ROOT.glob("[0-9][0-9]-*.ipynb"))
README = (ROOT / "README.md").read_text(encoding="utf-8")

# | 01 | [High CPU](01-high-cpu.ipynb) | ... | ✅ |
ROW = re.compile(r"^\|\s*(\d{2})\s*\|\s*\[[^\]]+\]\(([^)]+\.ipynb)\)\s*\|.*\|\s*([^|]+?)\s*\|\s*$", re.M)
INDEX = {link: status for _, link, status in ROW.findall(README)}


def code_cells(path):
    return [c for c in nbformat.read(path, as_version=4).cells if c.cell_type == "code"]


def test_there_are_seven_numbered_labs():
    assert [p.name[:2] for p in NOTEBOOKS] == [f"{i:02d}" for i in range(1, 8)]


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda p: p.name)
def test_notebook_is_valid(path):
    nbformat.validate(nbformat.read(path, as_version=4))


def test_readme_lists_every_notebook_and_nothing_else():
    assert sorted(INDEX) == [p.name for p in NOTEBOOKS]


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda p: p.name)
def test_recorded_run_column_matches_the_saved_outputs(path):
    cells = code_cells(path)
    with_output = sum(1 for c in cells if c.outputs)
    status = INDEX[path.name]
    if status == "✅":
        assert with_output > 0, f"{path.name} is marked as recorded but has no outputs"
    elif status == "—":
        assert with_output == 0, f"{path.name} is marked as not recorded but has outputs"
    elif status == "Partial":
        assert 0 < with_output < len(cells), f"{path.name} is marked Partial"
    else:
        pytest.fail(f"Unknown 'Recorded run' value for {path.name}: {status!r}")


def test_readme_links_resolve():
    for target in re.findall(r"\]\(([^)#:]+)\)", README):
        assert (ROOT / target).exists(), f"README links to missing file {target}"
