"""B1 fail-closed regression tests for local per-release provenance."""
from __future__ import annotations

import base64
import csv
import hashlib
import io
import json
import time
import zipfile
from pathlib import Path

import pytest

from runner_mcp import local_release_manifest as manifest

COMMIT = "683b7a5c96d92f29201090baf7eeb6f5908c63f4"
VERSION = "0.1.245"
EPOCH = "b" * 32


def _fixture(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    root = tmp_path / COMMIT
    package = root / "venv" / "lib" / "python3.12" / "site-packages" / "runner_mcp"
    package.mkdir(parents=True)
    package.joinpath("__init__.py").write_bytes(b'__version__ = "0.1.245"\n')
    python = root / "venv" / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.write_bytes(b"not an executable, only a fixture")
    # Synthetic target venv distribution metadata is not the currently
    # executing test runner's distribution; the publisher must read TARGET.
    dist_info = package.parent / "aifordable_runner_mcp-0.1.245.dist-info"
    dist_info.mkdir(mode=0o700)
    (dist_info / "METADATA").write_text(
        "Metadata-Version: 2.1\nName: aifordable-runner-mcp\nVersion: 0.1.245\n"
    )
    wheel = tmp_path / "aifordable_runner_mcp-0.1.245-py3-none-any.whl"
    row = "runner_mcp/__init__.py"
    raw = package.joinpath("__init__.py").read_bytes()
    content_hash = base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).rstrip(b"=").decode()
    data = io.StringIO(newline="")
    writer = csv.writer(data)
    writer.writerow([row, f"sha256={content_hash}", str(len(raw))])
    writer.writerow(["aifordable_runner_mcp-0.1.245.dist-info/RECORD", "", ""])
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr(row, raw)
        archive.writestr("aifordable_runner_mcp-0.1.245.dist-info/RECORD", data.getvalue())
    wheel.chmod(0o600)
    monkeypatch.setattr(manifest, "version", lambda _: VERSION)
    monkeypatch.setattr(
        manifest, "offline_installed_record_preflight",
        lambda *_: {"state": "offline_installed_record_match"},
    )
    return root, package, python, wheel


def _publish(root: Path, package: Path, wheel: Path):
    return manifest.publish_release_manifest(
        release_root=root, source_revision=COMMIT, wheel=wheel,
        installed_package=package,
        expected_wheel_sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
    )


def test_manifest_publisher_exact_pins_and_no_clobber(tmp_path, monkeypatch):
    root, package, _python, wheel = _fixture(tmp_path, monkeypatch)
    # Simulate an older process preparing an independently installed target.
    monkeypatch.setattr(manifest, "version", lambda _: "0.1.246")
    digest = _publish(root, package, wheel)
    raw = (root / "release-manifest.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    assert (root / "release-manifest.json").stat().st_mode & 0o077 == 0
    data = json.loads(raw)
    assert data == {
        "schema": manifest.SCHEMA, "project": "runner-mcp",
        "commit": COMMIT, "version": VERSION,
        "wheel_sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
        "record_sha256": manifest._wheel_record_digest(wheel),
    }
    assert manifest._release_material(root, package, VERSION) is not None
    with pytest.raises(manifest.LocalReleaseManifestError):
        _publish(root, package, wheel)
    assert (root / "release-manifest.json").read_bytes() == raw


def test_manifest_rejects_bad_pin_without_writing(tmp_path, monkeypatch):
    root, package, _python, wheel = _fixture(tmp_path, monkeypatch)
    with pytest.raises(manifest.LocalReleaseManifestError, match="SHA mismatch"):
        manifest.publish_release_manifest(
            release_root=root, source_revision=COMMIT, wheel=wheel,
            installed_package=package, expected_wheel_sha256="a" * 64,
        )
    assert not (root / "release-manifest.json").exists()


@pytest.mark.parametrize("corruption", ["wrong-commit", "wrong-record", "duplicate-key", "symlink", "wheel"])
def test_manifest_rejects_tampering(tmp_path, monkeypatch, corruption):
    root, package, _python, wheel = _fixture(tmp_path, monkeypatch)
    _publish(root, package, wheel)
    path = root / "release-manifest.json"
    if corruption == "symlink":
        saved = root / "saved.json"
        path.rename(saved)
        path.symlink_to(saved)
    elif corruption == "wheel":
        (root / "wheels" / wheel.name).write_bytes(b"tamper")
    else:
        d = json.loads(path.read_text())
        if corruption == "wrong-commit":
            d["commit"] = "a" * 40
        elif corruption == "wrong-record":
            d["record_sha256"] = "a" * 64
        else:
            text = path.read_text().strip()
            path.write_text(text[:-1] + ',"commit":"' + COMMIT + '"}')
            assert manifest._release_material(root, package, VERSION) is None
            return
        path.write_text(json.dumps(d))
    assert manifest._release_material(root, package, VERSION) is None


def test_local_runtime_proof_requires_prestart_complete_process(tmp_path, monkeypatch):
    root, package, python, wheel = _fixture(tmp_path, monkeypatch)
    _publish(root, package, wheel)
    monkeypatch.setattr(manifest, "_installed_files_predate_process", lambda *_: True)
    monkeypatch.setattr(manifest, "_current_python_imports_are_installed", lambda *_: True)
    monkeypatch.setattr(manifest, "_loaded_code_matches_installed_sources", lambda *_: True)
    valid_observation = {
        "loadedCodeObjectDigest": "c" * 64,
        "loadedCodeObservationComplete": True,
        "moduleRosterComplete": True,
        "loadedVersionMatchesInstalled": True,
    }
    monkeypatch.setattr(
        manifest, "observe_current_process_modules", lambda **_: valid_observation,
    )
    started_ns = time.time_ns() + 2_000_000_000
    monkeypatch.setattr(manifest, "_process_generation", lambda: (19, started_ns))
    proof = manifest.observe_local_serving_release(
        loaded_version=VERSION, serving_epoch=EPOCH,
        executable=python, installed_package=package,
    )
    assert proof is not None
    assert proof.source_revision == COMMIT
    assert proof.build_version == VERSION
    assert proof.selected_loaded_code_sha256 == "c" * 64
    monkeypatch.setattr(manifest, "_process_generation", lambda: (19, 1))
    assert manifest.observe_local_serving_release(
        loaded_version=VERSION, serving_epoch=EPOCH,
        executable=python, installed_package=package,
    ) is None


def test_unknown_local_release_never_infers_history(tmp_path, monkeypatch):
    root, package, python, _wheel = _fixture(tmp_path, monkeypatch)
    assert manifest.observe_local_serving_release(
        loaded_version=VERSION, serving_epoch=EPOCH,
        executable=python, installed_package=package,
    ) is None
    assert manifest._decode_manifest(b'{"schema":"bad"}') is None
    assert manifest._decode_manifest(b'{"commit":"x","commit":"y"}') is None
    assert manifest._installed_release_root(root / "other" / "bin" / "python", package) is None
    python.unlink()
    python.symlink_to(root / "venv" / "bin" / "nonexistent")
    assert manifest._installed_release_root(python, package) is None



def test_local_runtime_stable_kernel_birth_survives_nanosecond_clock_drift(
    tmp_path, monkeypatch,
):
    """Real CLOCK_BOOTTIME/wallclock sampling varies across same process reads.

    Accept unchanged kernel /proc startticks with a slightly different
    conservative estimate. Deny a genuinely changed kernel starttick.
    """
    root, package, python, wheel = _fixture(tmp_path, monkeypatch)
    _publish(root, package, wheel)
    monkeypatch.setattr(manifest, "_installed_files_predate_process", lambda *_: True)
    monkeypatch.setattr(manifest, "_current_python_imports_are_installed", lambda *_: True)
    monkeypatch.setattr(manifest, "_loaded_code_matches_installed_sources", lambda *_: True)
    monkeypatch.setattr(
        manifest, "observe_current_process_modules",
        lambda **_: {
            "loadedCodeObjectDigest": "c" * 64,
            "loadedCodeObservationComplete": True,
            "moduleRosterComplete": True,
            "loadedVersionMatchesInstalled": True,
        },
    )
    started_ns = time.time_ns() + 2_000_000_000
    stable_ticks_drifting_ns = iter([
        (19, started_ns), (19, started_ns - 15_000),
    ])
    monkeypatch.setattr(
        manifest, "_process_generation", lambda: next(stable_ticks_drifting_ns),
    )
    assert manifest.observe_local_serving_release(
        loaded_version=VERSION, serving_epoch=EPOCH,
        executable=python, installed_package=package,
    ) is not None

    distinct_generation = iter([
        (19, started_ns), (20, started_ns - 15_000),
    ])
    monkeypatch.setattr(
        manifest, "_process_generation", lambda: next(distinct_generation),
    )
    assert manifest.observe_local_serving_release(
        loaded_version=VERSION, serving_epoch=EPOCH,
        executable=python, installed_package=package,
    ) is None
