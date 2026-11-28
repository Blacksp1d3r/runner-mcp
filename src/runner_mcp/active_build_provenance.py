"""#669: bind the existing wheel receipt to the serving Python generation.

This module REUSES artifact_receipt_preflight and serving_process_readonly.
It introduces no receipt writer, store, scheduler, signer, relay or updater.
The independent existing A7 owner must authenticate release provenance, PID,
start ticks, serving endpoint and the selected loaded-code digest. A caller
supplied callback, a wheel RECORD or a Python dataclass is never self-trust.
The old 0.1.88 one-time D-0037 admission remains outside this newer gate.
"""

from __future__ import annotations

import ast
import base64
import contextlib
import csv
import dataclasses
import hashlib
import io
import json
import marshal
import os
import re
import reprlib
import stat
import sys
import time
import zipfile
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import CodeType, FunctionType, ModuleType

from .artifact_receipt_preflight import offline_artifact_receipt_preflight
from .offline_installed_record_preflight import offline_installed_record_preflight
from .serving_process_readonly import (
    _module_code_items,
    _normalized_code,
    observe_current_process_modules,
)

_REV = re.compile(r"[a-f0-9]{40}\Z")
_SHA = re.compile(r"[a-f0-9]{64}\Z")
_MAX_WHEEL = 100 * 1024 * 1024
_MAX_MEMBERS = 4096
_MAX_SOURCE_FILES = 4096
_MAX_ENTRY = 16 * 1024 * 1024
_SCHEMA = "runner-mcp/active-build-owner-challenge/v1"


@dataclass(frozen=True, slots=True)
class ActiveBuildOwnerChallenge:
    """In-process facts to be verified by the independent existing owner.

    Do NOT serialize to MCP: pid/startticks, private paths and owner controls
    must remain local. The owner must bind these to the live loopback server,
    executable/release slot and retained signed wheel/receipt; same-host input
    strings or a self-report cannot do that.
    """

    schema: str
    source_revision: str
    artifact_digest: str
    loaded_version: str
    serving_epoch: str
    pid: int
    start_ticks: int
    selected_loaded_code_sha256: str
    self_update_job_id: str | None = None
    rollback_baseline_revision: str | None = None
    rollback_baseline_wheel_sha256: str | None = None


@dataclass(frozen=True, slots=True)
class ActiveBuildOwnerInputs:
    """Inputs provisioned by existing privileged installer/A7 owner, NOT env.

    No new credential/store. The verifier MUST independently check the real
    process, connected socket identity, owner seal and published wheel source.
    """

    receipt: Path
    wheel: Path
    installed_package: Path
    independent_owner_verifier: Callable[[ActiveBuildOwnerChallenge], bool]
    # Optional immutable lineage from EXISTING SelfUpdatePackageInstaller.
    # Manual wheel installs may instead be attested directly by the owner.
    lineage: Path | None = None


@dataclass(frozen=True, slots=True)
class QualifiedActiveBuild:
    """One authenticated serving-generation *candidate*, not release authority."""

    source_revision: str
    artifact_digest: str
    build_version: str
    serving_epoch: str
    selected_loaded_code_sha256: str


def _valid(value: object, regex: re.Pattern[str]) -> bool:
    return type(value) is str and regex.fullmatch(value) is not None


def _validated_self_update_lineage(
    lineage: Path, wheel: Path, receipt: Path, revision: str, digest: str,
) -> tuple[str, str | None, str | None] | None:
    """Read existing owner-private job lineage, never infer signing authority.

    The exact job-ID and rollback relationship remain available after the
    temporary SelfUpdateManager transaction is cleared. An absent, changed,
    foreign, group-writable or symlinked lineage always fails closed.
    """
    try:
        if (
            not isinstance(lineage, Path) or not lineage.is_absolute()
            or lineage.parent != wheel.parent or receipt.parent != wheel.parent
            or not _valid(digest, _SHA) or lineage.is_symlink()
        ):
            return None
        info = lineage.lstat()
        if (
            not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
            or info.st_nlink != 1 or info.st_mode & 0o077
            or not 0 < info.st_size <= 2048
        ):
            return None
        raw = lineage.read_bytes()
        if len(raw) != info.st_size or not raw.endswith(b"\n"):
            return None
        data = json.loads(raw)
        if not isinstance(data, dict) or set(data) != {
            "schema_version", "job_id", "source_revision", "artifact_digest",
            "receipt_sha256", "baseline_revision", "baseline_wheel_sha256",
        } or data["schema_version"] != "runner-mcp/self-update-wheel-lineage/v1":
            return None
        job = data["job_id"]
        baseline = data["baseline_revision"]
        baseline_digest = data["baseline_wheel_sha256"]
        if (
            not _valid(job, re.compile(r"[0-9a-f]{32}\Z"))
            or lineage.name != digest + "." + job + ".lineage.json"
            or data["source_revision"] != revision
            or data["artifact_digest"] != digest
            or not _valid(data["receipt_sha256"], _SHA)
            or hashlib.sha256(receipt.read_bytes()).hexdigest() != data["receipt_sha256"]
            or (baseline is None) != (baseline_digest is None)
            or (baseline is not None and (
                not _valid(baseline, _REV)
                or not _valid(baseline_digest, _SHA)
            ))
        ):
            return None
        return job, baseline, baseline_digest
    except (OSError, ValueError, TypeError, UnicodeError, KeyError):
        return None


def _process_generation() -> tuple[int, int] | None:
    """Current Linux PID start ticks and conservative high-resolution start time.

    /proc/stat btime only has SECOND resolution: freshly restarted servers
    could be rejected despite an already-complete pip install. CLOCK_BOOTTIME
    and wall-time are sampled together and the earlier wall sample is used
    as the conservative lower bound. Missing clock => fail closed.
    """
    try:
        raw = Path("/proc/self/stat").read_text(encoding="ascii")
        tail = raw.rsplit(")", 1)[1].split()
        ticks = int(tail[19])  # field 22; tail begins at field 3
        hz = os.sysconf("SC_CLK_TCK")
        before_wall_ns = time.time_ns()
        uptime_ns = time.clock_gettime_ns(time.CLOCK_BOOTTIME)
        started_ns = before_wall_ns - uptime_ns + ticks * 1_000_000_000 // hz
        return (ticks, started_ns) if ticks > 0 and started_ns > 0 else None
    except (OSError, IndexError, ValueError, AttributeError, ZeroDivisionError):
        return None


def _wheel_record_matches(wheel: Path, expected_digest: str) -> bool:
    """Validate complete wheel RECORD against bytes, bounded in one read.

    The existing private capture pins wheel inode and raw hash. This secondary
    read is only a consistency check, never an independent publisher signature.
    """
    try:
        info = wheel.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_nlink != 1
            or info.st_size > _MAX_WHEEL
            or info.st_size < 100
            or info.st_mode & 0o022
        ):
            return False
        if not hasattr(os, "O_NOFOLLOW"):
            return False
        flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        with os.fdopen(os.open(wheel, flags), "rb") as handle:
            opened = os.fstat(handle.fileno())
            if (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns) != (
                opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns
            ):
                return False
            raw = handle.read(_MAX_WHEEL + 1)
            if len(raw) != info.st_size or hashlib.sha256(raw).hexdigest() != expected_digest:
                return False
            after = os.fstat(handle.fileno())
            now = wheel.lstat()
            for newer in (after, now):
                if (newer.st_dev, newer.st_ino, newer.st_size, newer.st_mtime_ns, newer.st_ctime_ns) != (
                    info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns
                ):
                    return False
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = archive.namelist()
            if len(members) > _MAX_MEMBERS or len(members) != len(set(members)):
                return False
            record_files = [p for p in members if p.endswith(".dist-info/RECORD")]
            if len(record_files) != 1:
                return False
            record = record_files[0]
            rows = list(csv.reader(io.StringIO(archive.read(record).decode("utf-8"))))
            if len(rows) != len(members) or len(rows) > _MAX_MEMBERS:
                return False
            seen: set[str] = set()
            total_expanded = 0
            for row in rows:
                if len(row) != 3:
                    return False
                name, hashed, size = row
                if (
                    name in seen or name not in members or name.startswith("/")
                    or ".." in Path(name).parts or "\\" in name
                ):
                    return False
                seen.add(name)
                entry = archive.getinfo(name)
                total_expanded += entry.file_size
                if (
                    entry.is_dir() or entry.file_size > _MAX_ENTRY
                    or total_expanded > _MAX_WHEEL
                    or stat.S_IFMT(entry.external_attr >> 16) == stat.S_IFLNK
                ):
                    return False
                if name == record:
                    if hashed or size:
                        return False
                    continue
                if not hashed.startswith("sha256=") or not size.isascii() or not size.isdecimal():
                    return False
                content = archive.read(name)
                checksum = base64.urlsafe_b64encode(hashlib.sha256(content).digest()).rstrip(b"=").decode("ascii")
                if hashed != "sha256=" + checksum or int(size) != len(content):
                    return False
            return seen == set(members)
    except (OSError, UnicodeError, ValueError, RuntimeError, KeyError, zipfile.BadZipFile, zipfile.LargeZipFile):
        return False


def _installed_files_predate_process(installed_package: Path, process_started_ns: int) -> bool:
    """Deny an in-place pip upgrade under old imports, even same version.

    Linux ctime is not a provenance signature. It is a necessary, conservative
    *anti-stale-process* check; the independent owner still verifies PID,
    executable and socket generation. Reject symlinks and unknown native code.
    """
    try:
        root = installed_package.resolve(strict=True)
        if installed_package.is_symlink() or root != installed_package:
            return False
        count = 0
        for current, dirs, files in os.walk(root, followlinks=False):
            for name in (*dirs, *files):
                candidate = Path(current) / name
                info = candidate.lstat()
                count += 1
                if count > _MAX_SOURCE_FILES * 3 or stat.S_ISLNK(info.st_mode):
                    return False
                if name.endswith((".so", ".pyd", ".dll", ".dylib")):
                    return False
                # Python may create __pycache__ during import AFTER boot.
                # Only the installed executable .py source, not ephemeral
                # bytecode caches or directory ctimes, must predate the PID.
                if name.endswith(".py") and (
                    not stat.S_ISREG(info.st_mode)
                    or info.st_ctime_ns > process_started_ns
                ):
                    return False
        return count > 0
    except (OSError, ValueError):
        return False


def _current_python_imports_are_installed(
    installed_package: Path, modules: Mapping[str, object],
) -> bool:
    """Every observed runner_mcp import must originate in the fixed package.

    Python metadata alone is insufficient: this checks the modules currently
    imported inside the actual server, not another interpreter's dist-info.
    """
    try:
        root = installed_package.resolve(strict=True)
        names = [name for name in modules if name == "runner_mcp" or name.startswith("runner_mcp.")]
        if not names or len(names) > _MAX_SOURCE_FILES:
            return False
        for name in names:
            module = modules[name]
            if type(module) is not ModuleType or module.__name__ != name:
                return False
            rel = name.split(".")[1:]
            file = Path(getattr(module, "__file__", ""))
            spec = getattr(module, "__spec__", None)
            origin = getattr(spec, "origin", None)
            if not file.is_absolute() or not file.is_file() or file.is_symlink():
                return False
            if origin != str(file):
                return False
            source = root.joinpath(*rel)
            if (file != source.with_suffix(".py") and file != source / "__init__.py"):
                return False
            if file.resolve(strict=True) != file:
                return False
        return True
    except (OSError, TypeError, ValueError, AttributeError):
        return False


def _code_comparison_bytes(code: CodeType) -> bytes:
    """Compare code structure, not incidental marshal reference sharing.

    Marshal v2 retains the code fields and constant values but does not encode
    object-reference sharing. The public loaded-code observation digest keeps
    its existing format; only this source-versus-loaded comparator changes.
    """
    return marshal.dumps(_normalized_code(code), 2)


def _declared_contextmanager_symbols(source: bytes) -> set[str]:
    """Recognize declarations even when the live wrapper/symbol is missing."""
    if b"contextmanager" not in source:
        return set()

    def decorated(node: ast.AST) -> bool:
        return type(node) is ast.FunctionDef and any(
            type(item) is ast.Name and item.id == "contextmanager"
            for item in node.decorator_list
        )

    result: set[str] = set()
    for node in ast.parse(source).body:
        if decorated(node):
            result.add(node.name)
        elif type(node) is ast.ClassDef:
            result.update(
                node.name + "." + member.name
                for member in node.body if decorated(member)
            )
    return result


def _matches_stdlib_contextmanager(
    module: ModuleType, symbol: str, actual: CodeType, expected: CodeType, source: bytes,
) -> bool:
    """Only the exact source-declared contextlib wrapper and its actual closure."""
    if (
        actual.co_filename != contextlib.__file__
        or actual.co_freevars != ("func",)
        or vars(module).get("contextmanager") is not contextlib.contextmanager
        or _code_comparison_bytes(actual)
        != _code_comparison_bytes(contextlib.contextmanager(lambda: None).__code__)
    ):
        return False
    owner_name, separator, member = symbol.partition(".")
    owner = vars(module).get(owner_name) if separator else module
    if separator and (type(owner) is not type or owner.__module__ != module.__name__):
        return False
    wrapper = vars(owner).get(member if separator else owner_name)
    if (
        type(wrapper) is not FunctionType
        or wrapper.__code__ is not actual
        or wrapper.__globals__ is not vars(contextlib)
        or wrapper.__module__ != module.__name__
        or wrapper.__qualname__ != symbol
        or wrapper.__closure__ is None or len(wrapper.__closure__) != 1
    ):
        return False
    wrapped = wrapper.__closure__[0].cell_contents
    if (
        type(wrapped) is not FunctionType
        or vars(wrapper).get("__wrapped__") is not wrapped
        or wrapped.__globals__ is not vars(module)
        or wrapped.__module__ != module.__name__
        or wrapped.__qualname__ != symbol
        or _code_comparison_bytes(wrapped.__code__) != _code_comparison_bytes(expected)
    ):
        return False
    body = ast.parse(source).body
    if separator:
        classes = [node for node in body if type(node) is ast.ClassDef and node.name == owner_name]
        if len(classes) != 1:
            return False
        body = classes[0].body
    definitions = [
        node for node in body
        if type(node) is ast.FunctionDef and node.name == (member if separator else owner_name)
    ]
    if len(definitions) != 1:
        return False
    decorators = definitions[0].decorator_list
    return (
        len(decorators) == 1 and type(decorators[0]) is ast.Name
        and decorators[0].id == "contextmanager"
    )


def _loaded_code_matches_installed_sources(
    installed_package: Path, modules: Mapping[str, object],
) -> bool:
    """Reject stale loaded function/method code, including same-version .pyc.

    Compare in-memory code objects with this interpreter's fresh compilation of
    source already checked against the wheel. Static module/class code only;
    arbitrary generated/decorated code fails closed except standard dataclass
    methods and an exact source-declared stdlib contextmanager with verified
    closure. Even a PASS does not prove
    import-time mutable globals or an independent authenticated owner.
    """
    try:
        for name, module in modules.items():
            if name != "runner_mcp" and not name.startswith("runner_mcp."):
                continue
            if type(module) is not ModuleType:
                return False
            path = Path(module.__file__)
            source = path.read_bytes()
            # Do NOT inherit this verifier module's future flags; reproduce the
            # installed module's own import compilation bytecode exactly.
            compiled = compile(source, str(path), "exec", dont_inherit=True)
            expected: dict[str, CodeType] = {}

            def collect(code: CodeType, *, expected: dict[str, CodeType], depth: int = 0) -> bool:
                if depth > 48:
                    return False
                for nested in code.co_consts:
                    if type(nested) is not CodeType:
                        continue
                    # Nested comprehensions may share a qualname. The
                    # enclosing source CodeType already hashes their bytes;
                    # only named top-level functions/class members need a
                    # direct symbol lookup below.
                    if nested.co_qualname not in expected:
                        expected[nested.co_qualname] = nested
                    if not collect(nested, expected=expected, depth=depth + 1):
                        return False
                return True

            if not collect(compiled, expected=expected):
                return False
            declared_wrappers = _declared_contextmanager_symbols(source)
            seen: set[str] = set()
            for symbol, actual in _module_code_items(name, module):
                if symbol in seen:
                    return False
                seen.add(symbol)
                on_source = expected.get(symbol)
                if on_source is None:
                    # dataclasses creates these methods at runtime; their
                    # contents are covered by the existing in-memory digest
                    # only, and owner separately qualifies the interpreter.
                    clsname, sep, member = symbol.partition(".")
                    cls = vars(module).get(clsname)
                    if not (
                        sep and type(cls) is type
                        and hasattr(cls, "__dataclass_fields__")
                        and member in {
                            "__init__", "__repr__", "__eq__", "__hash__",
                            "__setattr__", "__delattr__", "__lt__", "__le__",
                            "__gt__", "__ge__",
                        }
                        and (
                            actual.co_filename == "<string>"
                            or (
                                member == "__repr__"
                                and marshal.dumps(_normalized_code(actual))
                                == marshal.dumps(_normalized_code(
                                    reprlib.recursive_repr()(lambda _self: "").__code__
                                ))
                            )
                            or (
                                # Python 3.12 generates the same dataclass
                                # recursion wrapper inside dataclasses.py,
                                # not reprlib.py. Match exact stdlib code and
                                # provenance; never exempt arbitrary wrappers.
                                member == "__repr__"
                                and actual.co_filename == dataclasses.__file__
                                and type(getattr(dataclasses, "_recursive_repr", None)) is FunctionType
                                and marshal.dumps(_normalized_code(actual))
                                == marshal.dumps(_normalized_code(
                                    dataclasses._recursive_repr(lambda _self: "").__code__
                                ))
                            )
                        )
                    ):
                        return False
                    continue
                if symbol in declared_wrappers:
                    if not _matches_stdlib_contextmanager(module, symbol, actual, on_source, source):
                        return False
                elif _code_comparison_bytes(actual) != _code_comparison_bytes(on_source):
                    return False
            if not declared_wrappers.issubset(seen):
                return False
            # property getters and setters are function objects held by a
            # descriptor, not exposed by _module_code_items. Check them too.
            for clsname, cls in vars(module).items():
                if type(cls) is not type or cls.__module__ != name:
                    continue
                for member, descriptor in vars(cls).items():
                    if type(descriptor) is not property:
                        continue
                    for function in (descriptor.fget, descriptor.fset, descriptor.fdel):
                        if function is None:
                            continue
                        if type(function) is not FunctionType:
                            return False
                        matching = expected.get(function.__code__.co_qualname)
                        if (
                            matching is None
                            or _code_comparison_bytes(function.__code__) != _code_comparison_bytes(matching)
                        ):
                            return False
        return True
    except (
        OSError, TypeError, ValueError, AttributeError, RuntimeError,
        OverflowError, RecursionError, KeyError, SyntaxError,
    ):
        return False


def qualify_serving_build(
    *,
    receipt: Path,
    wheel: Path,
    installed_package: Path,
    loaded_version: str,
    installed_version: str,
    serving_epoch: str,
    independent_owner_verifier: Callable[[ActiveBuildOwnerChallenge], bool] | None,
    modules: Mapping[str, object] | None = None,
    lineage: Path | None = None,
    installed_record_required: bool = False,
) -> QualifiedActiveBuild | None:
    """Read existing bytes and live code, then demand an independent owner.

    The external verifier is NOT instantiated from environment/user messages;
    it must be the already privileged original A7 owner bound to this exact
    process/socket/executable and trusted wheel source provenance. Default
    None and any missing, stale, corrupt or ambiguous evidence => DENY.
    """
    try:
        if not callable(independent_owner_verifier):
            return None
        if not all(isinstance(p, Path) and p.is_absolute() for p in (receipt, wheel, installed_package)):
            return None
        if (
            type(loaded_version) is not str or loaded_version != installed_version
            or not loaded_version or len(loaded_version) > 64
            or not _valid(serving_epoch, re.compile(r"[a-f0-9]{32}\Z"))
        ):
            return None
        generation = _process_generation()
        if generation is None:
            return None
        ticks, process_started_ns = generation
        receipt_state = offline_artifact_receipt_preflight(receipt, wheel, installed_package)
        if receipt_state.get("state") != "offline_bytes_match":
            return None
        with receipt.open("rb") as handle:
            raw_receipt = handle.read(64 * 1024 + 1)
        if len(raw_receipt) > 64 * 1024:
            return None
        saved = json.loads(raw_receipt)
        if not isinstance(saved, dict) or offline_artifact_receipt_preflight(
            receipt, wheel, installed_package, expected_receipt=saved,
        ).get("state") != "offline_bytes_match":
            return None
        source_revision, wheel_sha = saved["source_revision"], saved["wheel_sha256"]
        if not _valid(source_revision, _REV) or not _valid(wheel_sha, _SHA):
            return None
        if not _wheel_record_matches(wheel, wheel_sha):
            return None
        # In the real MCP owner route the pip-installed RECORD must match the
        # exact, owner-pinned wheel. Legacy synthetic unit fixtures that only
        # model .py files use the direct non-authorizing helper without this.
        if installed_record_required and offline_installed_record_preflight(
            wheel, installed_package, wheel_sha,
        ).get("state") != "offline_installed_record_match":
            return None
        bound_lineage: tuple[str, str | None, str | None] | None = None
        if lineage is not None:
            bound_lineage = _validated_self_update_lineage(
                lineage, wheel, receipt, source_revision, wheel_sha,
            )
            if bound_lineage is None:
                return None
        if not _installed_files_predate_process(installed_package, process_started_ns):
            return None
        current = sys.modules if modules is None else modules
        if not _current_python_imports_are_installed(installed_package, current):
            return None
        if not _loaded_code_matches_installed_sources(installed_package, current):
            return None
        observation = observe_current_process_modules(
            imported_version=loaded_version,
            installed_distribution_version=installed_version,
            modules=current,
        )
        digest = observation.get("loadedCodeObjectDigest")
        if (
            observation.get("loadedCodeObservationComplete") is not True
            or observation.get("moduleRosterComplete") is not True
            or observation.get("loadedVersionMatchesInstalled") is not True
            or not _valid(digest, _SHA)
        ):
            return None
        challenge = ActiveBuildOwnerChallenge(
            schema=_SCHEMA, source_revision=source_revision,
            artifact_digest=wheel_sha, loaded_version=loaded_version,
            serving_epoch=serving_epoch, pid=os.getpid(), start_ticks=ticks,
            selected_loaded_code_sha256=digest,
            self_update_job_id=(bound_lineage[0] if bound_lineage else None),
            rollback_baseline_revision=(bound_lineage[1] if bound_lineage else None),
            rollback_baseline_wheel_sha256=(bound_lineage[2] if bound_lineage else None),
        )
        if independent_owner_verifier(challenge) is not True:
            return None
        # Fail closed if wheel/receipt or source generation drifted during the
        # external owner check; post-update in-place writes need a fresh boot.
        if (offline_artifact_receipt_preflight(
                receipt, wheel, installed_package, expected_receipt=saved,
            ).get("state")
                != "offline_bytes_match"
                or not _installed_files_predate_process(installed_package, process_started_ns)
                or not _loaded_code_matches_installed_sources(installed_package, current)
                or (lineage is not None and _validated_self_update_lineage(
                    lineage, wheel, receipt, source_revision, wheel_sha,
                ) != bound_lineage)
                or (installed_record_required and offline_installed_record_preflight(
                    wheel, installed_package, wheel_sha,
                ).get("state") != "offline_installed_record_match")):
            return None
        # Re-observe the exact process and measured code after the owner check.
        # A removed function, changed module origin or stale epoch must not
        # retain the earlier challenge digest merely because disk still matches.
        current_generation = _process_generation()
        if (
            current_generation is None
            or current_generation[0] != ticks
            or os.getpid() != challenge.pid
            or (modules is None and sys.modules is not current)
            or not _current_python_imports_are_installed(installed_package, current)
        ):
            return None
        final_observation = observe_current_process_modules(
            imported_version=loaded_version,
            installed_distribution_version=installed_version,
            modules=current,
        )
        if final_observation != observation:
            return None
        return QualifiedActiveBuild(
            source_revision=source_revision, artifact_digest=wheel_sha,
            build_version=loaded_version, serving_epoch=serving_epoch,
            selected_loaded_code_sha256=digest,
        )
    except (OSError, RuntimeError, KeyError, TypeError, ValueError, OverflowError, AttributeError):
        return None


def observe_owner_qualified_serving_build(
    owner: ActiveBuildOwnerInputs | None, *, loaded_version: str,
    installed_version: str, serving_epoch: str,
) -> QualifiedActiveBuild | None:
    """Single existing owner readback invoked by build_identity and status.

    The 0.1.88 D-0037 bootstrap does NOT require this new implementation.
    A newly activated release must pass it on its CURRENT serving generation.
    """
    if type(owner) is not ActiveBuildOwnerInputs:
        return None
    return qualify_serving_build(
        receipt=owner.receipt, wheel=owner.wheel,
        installed_package=owner.installed_package,
        loaded_version=loaded_version, installed_version=installed_version,
        serving_epoch=serving_epoch,
        independent_owner_verifier=owner.independent_owner_verifier,
        lineage=owner.lineage,
        installed_record_required=True,
    )
