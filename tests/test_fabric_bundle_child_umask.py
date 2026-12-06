"""F35 #1400: first-party Fabric bundle children keep private creation modes.

No network, package install, service access, root rights, or existing release paths.
"""
from __future__ import annotations

import stat
import subprocess
import sys
from pathlib import Path

from runner_mcp.fabric_update import FabricUpdateManager


def _manager_with_runner(runner):
    manager = object.__new__(FabricUpdateManager)
    manager._runner = runner
    return manager


def test_bundle_child_passes_private_umask_to_runner(tmp_path: Path) -> None:
    seen: list[dict] = []

    def spy(argv, **kwargs):
        seen.append(kwargs)
        return subprocess.CompletedProcess(argv, 0, "", "")

    manager = _manager_with_runner(spy)
    result = manager._run_bundle_command(
        [sys.executable, "-c", "pass"],
        cwd=tmp_path,
        env={"PATH": "/usr/bin:/bin"},
        category="fabric_bundle_build_failed",
        timeout=5,
    )

    assert result.returncode == 0
    assert len(seen) == 1
    assert seen[0]["umask"] == 0o077
    assert seen[0]["shell"] is False
    assert seen[0]["stdin"] == subprocess.DEVNULL


def test_bundle_child_physically_creates_private_directory(tmp_path: Path) -> None:
    """An actual child using default mkdir(0777) must end in private 0700."""
    manager = _manager_with_runner(subprocess.run)
    result = manager._run_bundle_command(
        [
            sys.executable, "-I", "-B", "-c",
            "import os; os.mkdir('child-created', 0o777)",
        ],
        cwd=tmp_path,
        env={"PATH": "/usr/bin:/bin"},
        category="fabric_bundle_build_failed",
        timeout=10,
        capture=True,
    )

    assert result.returncode == 0
    assert stat.S_IMODE((tmp_path / "child-created").stat().st_mode) == 0o700
