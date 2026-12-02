# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: project-root-identity-tests | Aangemaakt in versie: 0.1.228 | Datum: 2026-11-30 | Doel: Projectmap herkenning en UNKNOWN grensgevallen testen
"""Focused tests for the read-only, root-marker based project identification."""
from __future__ import annotations

import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory

SOURCE = Path(__file__).resolve().parents[1] / "tools/kop/identify_project.py"
SPEC = importlib.util.spec_from_file_location("kop_identify_project", SOURCE)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def marker(folder: Path, project: str = "Fiscero") -> None:
    (folder / "PROJECT_IDENTITY").write_text(
        "schema=blacksp1d3r.project-identity/v1\n"
        "owner=Blacksp1d3r\n"
        f"project={project}\n"
        f"repository=Blacksp1d3r/{project}\n"
        "purpose=Projectbestanden lokaal herkennen\n", encoding="utf-8",
    )


def test_finds_nearest_owner_in_nested_project_folder() -> None:
    with TemporaryDirectory() as temp:
        outer = Path(temp)
        marker(outer, "Fiscero")
        nested = outer / "nested"
        nested.mkdir()
        marker(nested, "Hive")
        child = nested / "one" / "two"
        child.mkdir(parents=True)
        result = MODULE.inspect(child)
        assert result is not None and result["project"] == "Hive"
        assert result["root"] == str(nested)


def test_identifies_file_within_root() -> None:
    with TemporaryDirectory() as temp:
        root = Path(temp)
        marker(root)
        data = root / "report.txt"
        data.write_text("demo", encoding="utf-8")
        result = MODULE.inspect(data)
        assert result is not None and result["repository"] == "Blacksp1d3r/Fiscero"


def test_unknown_if_marker_absent_or_path_nonexistent() -> None:
    with TemporaryDirectory() as temp:
        root = Path(temp)
        assert MODULE.inspect(root) is None
        assert MODULE.inspect(root / "absent") is None


def test_refuses_bad_repository_and_duplicate_fields() -> None:
    with TemporaryDirectory() as temp:
        root = Path(temp)
        marker(root)
        p = root / "PROJECT_IDENTITY"
        p.write_text(p.read_text(encoding="utf-8").replace("Blacksp1d3r/Fiscero", "Blacksp1d3r/Other"), encoding="utf-8")
        assert MODULE.inspect(root) is None
        marker(root)
        p.write_text(p.read_text(encoding="utf-8") + "owner=Other\n", encoding="utf-8")
        assert MODULE.inspect(root) is None


def test_refuses_symlink_marker() -> None:
    with TemporaryDirectory() as temp:
        root = Path(temp)
        elsewhere = root / "elsewhere"
        elsewhere.mkdir()
        marker(elsewhere)
        (root / "PROJECT_IDENTITY").symlink_to(elsewhere / "PROJECT_IDENTITY")
        assert MODULE.inspect(root) is None


def test_refuses_owner_conflicting_with_repository_owner() -> None:
    with TemporaryDirectory() as temp:
        root = Path(temp)
        marker(root)
        file = root / "PROJECT_IDENTITY"
        file.write_text(
            file.read_text(encoding="utf-8").replace(
                "owner=Blacksp1d3r", "owner=Impersonator"
            ),
            encoding="utf-8",
        )
        assert MODULE.inspect(root) is None


def test_nested_git_repository_does_not_inherit_parent_identity() -> None:
    with TemporaryDirectory() as temp:
        outer = Path(temp)
        marker(outer)
        nested = outer / "nested-project"
        nested.mkdir()
        (nested / ".git").mkdir()
        child = nested / "src"
        child.mkdir()
        assert MODULE.inspect(child) is None
        marker(nested, "Hive")
        result = MODULE.inspect(child)
        assert result is not None
        assert result["project"] == "Hive"
        assert result["root"] == str(nested)
