"""Repo baseline rules (D-42): plain reads of repo files, no extra tooling."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def test_makefile_pins_an_exact_prettier_version() -> None:
    assert re.search(r"prettier@\d+\.\d+\.\d+\b", _read("Makefile"))


def test_check_target_runs_md() -> None:
    row = next(r for r in _read("Makefile").splitlines() if r.startswith("check:"))
    assert "md" in row.split()[1:]


def test_prettierignore_skips_generated_structure() -> None:
    assert "docs/STRUCTURE.md" in _read(".prettierignore").splitlines()
