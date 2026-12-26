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


def test_precommit_runs_gitleaks_at_a_pinned_rev() -> None:
    text = _read(".pre-commit-config.yaml")
    assert "https://github.com/gitleaks/gitleaks" in text


def test_precommit_pins_every_repo_by_sha() -> None:
    revs = re.findall(r"^\s+rev:\s*(\S+)", _read(".pre-commit-config.yaml"), re.MULTILINE)
    assert len(revs) >= 2
    assert all(re.fullmatch(r"[0-9a-f]{40}", rev) for rev in revs)


def test_precommit_guards_master_and_checks_commit_messages() -> None:
    text = _read(".pre-commit-config.yaml")
    assert re.search(r"--branch,\s*master\b", text)
    assert "id: commit-msg-format" in text


def test_precommit_runs_pytest_on_push() -> None:
    text = _read(".pre-commit-config.yaml")
    assert "entry: uv run --locked pytest" in text
    assert re.search(r"stages:\s*\[pre-push\]", text)


def test_makefile_has_a_hooks_install_target() -> None:
    assert re.search(r"^hooks-install:", _read("Makefile"), re.MULTILINE)


def test_precommit_has_every_planned_hook() -> None:
    text = _read(".pre-commit-config.yaml")
    planned = (
        "codespell",
        "pyproject-fmt",
        "ruff-fix",
        "ruff-format",
        "mypy",
        "uv-lock",
        "prettier",
        "gitleaks",
        "detect-private-key",
        "commit-msg-format",
        "pytest",
    )
    assert [hook for hook in planned if f"id: {hook}" not in text] == []


def test_precommit_uv_runs_use_the_lockfile_as_is() -> None:
    entries = re.findall(r"entry:\s*(uv run\b.*)", _read(".pre-commit-config.yaml"))
    assert entries
    assert all("--locked" in entry for entry in entries)


def test_prettier_pin_is_the_same_in_makefile_and_precommit() -> None:
    make = re.search(r"prettier@(\d+\.\d+\.\d+)", _read("Makefile"))
    hook = re.search(r'"prettier@(\d+\.\d+\.\d+)"', _read(".pre-commit-config.yaml"))
    assert make is not None
    assert hook is not None
    assert make.group(1) == hook.group(1)


def test_makefile_hooks_target_pins_the_precommit_version() -> None:
    assert re.search(r"pre-commit@\d+\.\d+\.\d+\b", _read("Makefile"))


def test_gitignore_ignores_env_but_keeps_the_example() -> None:
    lines = _read(".gitignore").splitlines()
    assert ".env" in lines
    assert "!.env.example" in lines


def test_dockerfile_installs_from_the_lockfile() -> None:
    assert "uv sync --locked --no-dev" in _read("Dockerfile")


def test_dockerfile_base_image_is_pinned_by_digest() -> None:
    assert re.search(r"^FROM\s+\S+@sha256:[0-9a-f]{64}\b", _read("Dockerfile"), re.MULTILINE)


def test_dockerfile_runs_as_a_non_root_user() -> None:
    assert re.search(r"^USER\s+(?!root\b)\S+", _read("Dockerfile"), re.MULTILINE)


def test_dockerignore_keeps_secrets_and_local_tooling_out_of_the_image() -> None:
    lines = _read(".dockerignore").splitlines()
    assert ".env" in lines
    assert "backup" in lines


def test_compose_has_a_healthcheck_on_api_and_ui() -> None:
    assert _read("docker-compose.yml").count("healthcheck:") == 2
