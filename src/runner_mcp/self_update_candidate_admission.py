"""#341: sealed, owner-approved TARGET wheel for the original self-update installer.

No public MCP tool, remote content, configured credentials, or new update engine.
An authorized, fixed owner port must independently supply the release wheel and
RECORD digests. The pip child opens a kernel-sealed FD, never the build pathname.
"""
from __future__ import annotations

import fcntl
import hashlib
import io
import os
import re
import stat
import tempfile
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .offline_installed_record_preflight import (
    _content_matches,
    _read_record,
    _safe_name,
)

_REVISION = re.compile(r"^[0-9a-f]{40}$")
_JOB = re.compile(r"^[0-9a-f]{32}$")
_SHA = re.compile(r"^[0-9a-f]{64}$")
_WHEEL = re.compile(
    r"^aifordable_runner_mcp-[A-Za-z0-9_.]+-py3-none-any\.whl$"
)
_MAX_WHEEL = 128 * 1024 * 1024
_MAX_UNPACKED = 256 * 1024 * 1024
_MAX_ENTRIES = 8192


class TargetAdmissionError(RuntimeError):
    """Fail closed without revealing private sources or installer arguments."""


@dataclass(frozen=True)
class OriginalTargetApproval:
    """A claim from an independently trusted fixed LOCAL owner callback.

    Constructing this value does not authenticate any issuer by itself.
    It must never be directly accepted from an MCP caller or a test stub in
    production. The owner must bind job, exact main commit, wheel and RECORD.
    """

    job_id: str
    target_commit: str
    wheel_sha256: str
    record_sha256: str
    owner_epoch: str


@dataclass(frozen=True)
class SealedTarget:
    path: Path
    fd: int
    wheel_sha256: str
    record_sha256: str


def _safe_wheel_record(data: bytes, filename: str) -> str:
    """Validate every wheel member and the complete original PEP-376 RECORD."""
    if not 100 <= len(data) <= _MAX_WHEEL or _WHEEL.fullmatch(filename) is None:
        raise TargetAdmissionError("Target wheel identity is invalid")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            infos = archive.infolist()
            if not 3 <= len(infos) <= _MAX_ENTRIES:
                raise TargetAdmissionError("Target wheel inventory is invalid")
            names = [entry.filename for entry in infos]
            if len(set(names)) != len(names):
                raise TargetAdmissionError("Target wheel duplicate inventory")
            if (
                any(
                    not _safe_name(info.filename)
                    or info.is_dir()
                    or info.file_size > _MAX_WHEEL
                    or stat.S_IFMT(info.external_attr >> 16) == stat.S_IFLNK
                    for info in infos
                )
                or sum(info.file_size for info in infos) > _MAX_UNPACKED
            ):
                raise TargetAdmissionError("Target wheel unsafe inventory")
            records = [
                name for name in names
                if name.startswith("aifordable_runner_mcp-")
                and name.endswith(".dist-info/RECORD")
                and name.count("/") == 1
            ]
            if len(records) != 1:
                raise TargetAdmissionError("Target wheel RECORD is missing")
            record = records[0]
            contents = archive.read(record)
            inventory = _read_record(contents, record_name=record)
            if inventory is None or set(inventory) != set(names):
                raise TargetAdmissionError("Target wheel RECORD inventory mismatch")
            for name in names:
                if name == record:
                    continue
                digest, size = inventory[name]
                if not _content_matches(archive.read(name), digest, size):
                    raise TargetAdmissionError("Target wheel RECORD digest mismatch")
            dist_info = record.removesuffix("/RECORD")
            if not filename.startswith(dist_info.removesuffix(".dist-info") + "-"):
                raise TargetAdmissionError("Target wheel filename/RECORD mismatch")
            metadata = archive.read(dist_info + "/METADATA")
            if b"Name: aifordable-runner-mcp\n" not in metadata.replace(
                b"\r\n", b"\n"
            ):
                raise TargetAdmissionError("Target wheel distribution mismatch")
            wheel = archive.read(dist_info + "/WHEEL")
            if b"Tag: py3-none-any\n" not in wheel.replace(b"\r\n", b"\n"):
                raise TargetAdmissionError("Target wheel tag mismatch")
            return hashlib.sha256(contents).hexdigest()
    except (OSError, KeyError, ValueError, zipfile.BadZipFile, RuntimeError) as exc:
        if isinstance(exc, TargetAdmissionError):
            raise
        raise TargetAdmissionError("Target wheel archive is invalid") from exc


@contextmanager
def sealed_target_wheel(
    wheel: Path,
    *,
    job_id: str,
    target_commit: str,
    approval: OriginalTargetApproval,
    owner_private_root: Path,
) -> Iterator[SealedTarget]:
    """Pin owner-checked original inode, then pass immutable Linux memfd to pip.

    Pip receives a .whl alias resolving to its *own inherited* sealed FD;
    any replacement of the original build path after this check is irrelevant.
    Missing Linux seals or exact independent owner hashes means STOP.
    """
    if (
        type(approval) is not OriginalTargetApproval
        or type(job_id) is not str
        or _JOB.fullmatch(job_id) is None
        or type(target_commit) is not str
        or _REVISION.fullmatch(target_commit) is None
        or approval.job_id != job_id
        or approval.target_commit != target_commit
        or type(approval.owner_epoch) is not str
        or not 1 <= len(approval.owner_epoch) <= 128
        or not all(c.isascii() and (c.isalnum() or c in "-_.") for c in approval.owner_epoch)
        or type(approval.wheel_sha256) is not str
        or _SHA.fullmatch(approval.wheel_sha256) is None
        or type(approval.record_sha256) is not str
        or _SHA.fullmatch(approval.record_sha256) is None
    ):
        raise TargetAdmissionError("Original target owner approval is unavailable")
    fd = -1
    try:
        if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "memfd_create"):
            raise TargetAdmissionError("Sealed target install is unavailable")
        info = wheel.lstat()
        parent = wheel.parent.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.geteuid()
            or info.st_nlink != 1
            or info.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
            or not 100 <= info.st_size <= _MAX_WHEEL
            or not stat.S_ISDIR(parent.st_mode)
            or parent.st_uid != os.geteuid()
            or parent.st_mode & 0o077
            or _WHEEL.fullmatch(wheel.name) is None
        ):
            raise TargetAdmissionError("Original staged target is unsafe")
        with os.fdopen(os.open(wheel, os.O_RDONLY | os.O_NOFOLLOW), "rb") as source:
            original = os.fstat(source.fileno())
            if _generation(original) != _generation(info):
                raise TargetAdmissionError("Original staged target changed")
            data = source.read(_MAX_WHEEL + 1)
            if (
                len(data) != info.st_size
                or _generation(os.fstat(source.fileno())) != _generation(info)
                or _generation(wheel.lstat()) != _generation(info)
            ):
                raise TargetAdmissionError("Original staged target changed")
        digest = hashlib.sha256(data).hexdigest()
        if digest != approval.wheel_sha256:
            raise TargetAdmissionError("Original target digest is not approved")
        record_digest = _safe_wheel_record(data, wheel.name)
        if record_digest != approval.record_sha256:
            raise TargetAdmissionError("Original target RECORD is not approved")
        flags = os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING
        fd = os.memfd_create("runner-mcp-approved-target", flags=flags)
        offset = 0
        while offset < len(data):
            offset += os.write(fd, data[offset:])
        seals = (
            fcntl.F_SEAL_WRITE | fcntl.F_SEAL_GROW
            | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_SEAL
        )
        fcntl.fcntl(fd, fcntl.F_ADD_SEALS, seals)
        if fcntl.fcntl(fd, fcntl.F_GET_SEALS) & seals != seals:
            raise TargetAdmissionError("Approved target cannot be sealed")
        if hashlib.sha256(os.pread(fd, len(data), 0)).hexdigest() != digest:
            raise TargetAdmissionError("Sealed target digest changed")
        with tempfile.TemporaryDirectory(
            dir=owner_private_root, prefix=".sealed-target-",
        ) as dirname:
            directory = Path(dirname)
            if directory.lstat().st_uid != os.geteuid() or (
                stat.S_IMODE(directory.lstat().st_mode) != 0o700
            ):
                raise TargetAdmissionError("Sealed target directory is unsafe")
            alias = directory / wheel.name
            alias.symlink_to(f"/proc/self/fd/{fd}")
            if os.readlink(alias) != f"/proc/self/fd/{fd}":
                raise TargetAdmissionError("Sealed target alias changed")
            yield SealedTarget(alias, fd, digest, record_digest)
    except (OSError, ValueError) as exc:
        raise TargetAdmissionError("Original target sealing is unavailable") from exc
    finally:
        if fd >= 0:
            os.close(fd)


def _generation(info: os.stat_result) -> tuple[int, ...]:
    return (
        info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid,
        info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns,
    )
