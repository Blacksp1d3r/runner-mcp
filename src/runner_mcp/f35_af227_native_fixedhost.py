# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35
"""The owner-local AF227 E8/D1 FILE + native systemd FixedHost composition.

No second updater or phase authority: the existing BoundedMaintenanceExecutor
uses this FixedHost; the existing F35 authority owns the durable reservation.
All effect methods require the *same live* F35 guard. AF227 alone authenticates
current file/inode/custody receipts; no digest is guessed from profile equality.
The module is inert unless explicitly assembled by the original private owner.
"""
from __future__ import annotations

import hashlib
import logging
from collections.abc import Callable
from contextvars import ContextVar
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Protocol

from .bounded_maintenance_executor import (
    Binding,
    CustodyProof,
    CustodyState,
    FabricPhaseAuthority,
    FixedHost,
    Generation,
    NormalPolicyProfile,
    Observation,
    Outcome,
    Phase,
    PhaseGuard,
    PolicySample,
    Promotion,
    Release,
    Request,
)
from .f35_original_api_native_manager import (
    NativeManagerUnproved,
    OriginalOwnerUserSystemd,
    OwnerSystemdSample,
)

_HEX = frozenset("0123456789abcdef")
_LOG = logging.getLogger(__name__)


def _sha(value: object) -> bool:
    return type(value) is str and len(value) == 64 and all(c in _HEX for c in value)


@dataclass(frozen=True, slots=True)
class AF227NativeDiskObservation:
    """Already authenticated by AF227's *actual* owner disk/inode/receipt reader.

    This record is not minted from selector equality by Runner-MCP. A native
    producer must verify original unit bytes, source tree, active drop-in file
    bytes+inode, retained receipts and recovery anchors for the exact operation.
    """

    operation: str
    profile: str  # original | held | ready | normal
    selector_digest: str
    custody: CustodyProof
    held_receipt_sha256: str | None = None
    ready_receipt_sha256: str | None = None
    normal_receipt_sha256: str | None = None


class AF227NativeCustodyReader(Protocol):
    def inspect_state(self, operation: str) -> AF227NativeDiskObservation:
        """An AF227-authoritative, fresh read of native disk + retained custody."""
        ...


def _af227_native_profile_hashes(reader: object) -> tuple[str, str, str]:
    """Exact AF227 owner native family, with independently sealed role bytes.

    The AF actor (not the caller's release plan) owns the immutable source
    digest, profile bytes, inode/receipt verifier and recovery family. D1 is
    never identified by subclassing the historical E8 reader or wheel.
    """
    try:
        from aifordable_api.af227_e8_native_custody import E8NativeCustodyReader
        from aifordable_api.af227_e8_native_files import (
            HELD_HASH,
            NORMAL_HASH,
            READY_HASH,
            E8NativeFiles,
        )
    except ImportError as exc:
        raise NativeManagerUnproved("AF227 original native family unavailable") from exc
    actor = getattr(reader, "_actor", None)
    if type(reader) is E8NativeCustodyReader and type(actor) is E8NativeFiles:
        expected = (HELD_HASH, READY_HASH, NORMAL_HASH)
    else:
        try:
            from aifordable_api.af227_d1_native import (
                D1_HELD_SHA256,
                D1_INSTALLED_RECORD,
                D1_NORMAL_SHA256,
                D1_READY_SHA256,
                D1_SOURCE,
                D1_TREE,
                D1_WHEEL,
                D1NativeCustodyReader,
                D1NativeFiles,
            )
        except ImportError as exc:
            raise NativeManagerUnproved("AF227 D1 native family unavailable") from exc
        if (
            type(reader) is not D1NativeCustodyReader
            or type(actor) is not D1NativeFiles
            or actor.source_revision != D1_SOURCE
            or actor.tree_sha256 != D1_TREE
            or actor.wheel_sha256 != D1_WHEEL
            or actor.installed_record_sha256 != D1_INSTALLED_RECORD
        ):
            raise NativeManagerUnproved("AF227 native actor/reader family mismatch")
        expected = (D1_HELD_SHA256, D1_READY_SHA256, D1_NORMAL_SHA256)
    profiles = getattr(actor, "profiles", None)
    if (
        type(profiles) is not dict
        or set(profiles) != {"held", "ready", "normal"}
        or any(
            type(raw) is not bytes or hashlib.sha256(raw).hexdigest() != digest
            for raw, digest in zip(
                (profiles["held"], profiles["ready"], profiles["normal"]),
                expected, strict=True,
            )
        )
    ):
        raise NativeManagerUnproved("AF227 native candidate profile bytes unproved")
    return expected


class AF227VerifiedCustodyAdapter:
    """Bridge the *real* AF227 NativeCustody into the existing FixedHost shape.

    NativeCustody.selector_digest is the ORIGINAL symlink ancestry, not the
    active Held/Ready/Normal drop-in. The AF reader separately checks the
    exact bytes, inode, hardlinks and receipts for its authenticated phase.
    """

    def __init__(self, native_reader: object, *, original_receipt_sha256: str):
        if not _sha(original_receipt_sha256):
            raise ValueError("original recovery receipt digest unavailable")
        self.native_reader = native_reader
        self._original_sha = original_receipt_sha256

    def inspect_state(self, operation: str) -> AF227NativeDiskObservation:
        try:
            from aifordable_api.af227_e8_native_custody import NativeCustody
        except ImportError as exc:
            raise NativeManagerUnproved("AF227 native custody reader unavailable") from exc
        held_hash, ready_hash, normal_hash = _af227_native_profile_hashes(
            self.native_reader,
        )
        result = self.native_reader.observe(operation, self._original_sha)
        if (
            type(result) is not NativeCustody
            or not _sha(result.receipt_digest)
            or result.original_receipt_digest != self._original_sha
            or not _sha(result.selector_digest)
        ):
            raise NativeManagerUnproved("native Original release and custody unavailable")
        roles = (
            result.held_receipt_sha256,
            result.ready_receipt_sha256,
            result.normal_receipt_sha256,
        )
        if any(value is not None and not _sha(value) for value in roles):
            raise NativeManagerUnproved("AF227 native retained role receipts malformed")
        native_phase = result.phase
        match native_phase:
            case "original":
                profile = "original"
                selector = result.selector_digest
                custody = CustodyProof(CustodyState.ORIGINAL, self._original_sha)
            case "original-prepared":
                profile = "original"
                selector = result.selector_digest
                custody = CustodyProof(CustodyState.PREPARED, self._original_sha)
                roles = (None, None, None)
            case "held":
                profile = "held"
                selector = held_hash
                # AF actor verifies Held's receipt separately while the
                # original owner-retained rollback receipt stays immutable.
                custody = CustodyProof(CustodyState.CANDIDATE, self._original_sha)
                if roles[0] != result.receipt_digest:
                    raise NativeManagerUnproved("AF227 Held role receipt differs from live proof")
            case "ready":
                profile = "ready"
                selector = ready_hash
                custody = CustodyProof(CustodyState.CANDIDATE, result.receipt_digest)
                if roles[1] != result.receipt_digest:
                    raise NativeManagerUnproved("AF227 Ready role receipt differs from live proof")
            case "normal":
                profile = "normal"
                selector = normal_hash
                custody = CustodyProof(CustodyState.CANDIDATE, result.receipt_digest)
                if roles[2] != result.receipt_digest:
                    raise NativeManagerUnproved("AF227 Normal role receipt differs from live proof")
            case _:
                raise NativeManagerUnproved("unknown AF227 native disk phase")
        return AF227NativeDiskObservation(
            operation=operation, profile=profile, selector_digest=selector,
            custody=custody, held_receipt_sha256=roles[0],
            ready_receipt_sha256=roles[1], normal_receipt_sha256=roles[2],
        )


@dataclass(frozen=True, slots=True)
class AF227LoadedOwnerObservation:
    """Bound externally to the actual original process, imported e8 code and wheel.

    This must be a verified owner observation, not the expected digest from
    a release plan or an HTTP health response alone.
    """

    generation: Generation
    artifact_digest: str
    readiness: str  # held | ready


class AF227LoadedOwnerReader(Protocol):
    def inspect_loaded(self, generation: Generation) -> AF227LoadedOwnerObservation:
        ...


@dataclass(frozen=True, slots=True)
class AF227LegacyOriginalObservation:
    """An authenticated OLD Original executable/wheel RECORD, NOT loaded code.

    The owner-local producer must independently pin the original immutable
    wheel and every installed source/RECORD, the actual process executable,
    argv, boot/PID/startticks and owner, and the original healthy listener.
    Unlike the new candidate, old Original has no in-process code headers.
    """

    generation: Generation
    installed_wheel_sha256: str
    readiness: str
    evidence_scope: str  # exactly legacy-original-process-wheel-record/v1


@dataclass(frozen=True, slots=True)
class AF227OriginalGitSourcePin:
    """Independent owner pins for a historical Git-installed Original only.

    The manifest SHA256 is the AF227-owner-defined domain-separated digest
    of the independently pinned exact Git package subtree (all source blobs),
    NOT the F35 audit TSV hash, a wheel, or imported-code digest. Installed
    RECORD is pinned separately. The reader checks all actual source bytes.
    """

    git_commit: str
    source_manifest_sha256: str
    installed_record_sha256: str


@dataclass(frozen=True, slots=True)
class AF227LegacyOriginalGitSourceObservation:
    """Owner-verified old Git source/installed RECORD, never a wheel claim.

    The AF227 producer must independently check the complete pinned Git
    package subtree against every installed .py, RECORD and the entry script,
    executable,
    owner, exact generation, original manager, listener and healthy response.
    This is not attestation of resident Python code objects in memory.
    """

    generation: Generation
    git_commit: str
    source_manifest_sha256: str
    installed_record_sha256: str
    readiness: str
    evidence_scope: str  # exactly legacy-original-process-git-source-record/v1


class AF227LegacyOriginalReader(Protocol):
    def inspect_original(
        self, generation: Generation,
    ) -> AF227LegacyOriginalObservation | AF227LegacyOriginalGitSourceObservation:
        """Read-only, owner-authenticated old Original provenance evidence."""
        ...


class AF227NativeFiles(Protocol):
    """Existing AF227 E8/D1 native file methods, not a new engine."""

    def prepare_held(self, operation: str) -> object: ...
    def publish_held(self, operation: str, receipt_sha256: str) -> object: ...
    def prepare_ready_from_held(self, operation: str, held_sha256: str) -> object: ...
    def publish_ready_from_held(self, operation: str, ready_sha256: str) -> object: ...
    def prepare_normal(
        self, operation: str, ready_sha256: str, original_sha256: str
    ) -> object: ...
    def recover_original_before_p(
        self, operation: str, ready_sha256: str
    ) -> object: ...
    def recover_original_from_held(
        self, operation: str, held_sha256: str
    ) -> object: ...


class AF227NativeFileSide(Protocol):
    """Exact AF227 owner-native E8 or D1 FixedHost file operations."""

    def select_candidate(self) -> None: ...
    def select_ready_candidate(self) -> None: ...
    def select_original(self) -> None: ...
    def publish_normal_policy(self) -> None: ...
    def recover_published_normal(self) -> None: ...
    def observe_original_twice(self) -> object: ...


class AF227SideFactory(Protocol):
    def __call__(
        self, *, files: AF227NativeFiles, reader: object,
        operation: str, original_receipt_sha256: str,
        held_receipt_sha256: str | None,
        ready_receipt_sha256: str | None,
        normal_receipt_sha256: str | None,
        current_c3_phase_receipt: Callable[[], str],
    ) -> AF227NativeFileSide: ...


class AuthenticatedC3PhaseAuthority(FabricPhaseAuthority, Protocol):
    def current_c3_phase_receipt(self, request: Request) -> str: ...

    def observed_phase_receipt(self, request: Request) -> str:
        """F35's exact durable *last observed* reservation journal SHA."""
        ...


def bind_existing_af227_file_side(
    *, files: AF227NativeFiles, reader: object,
    operation: str, original_receipt_sha256: str,
    held_receipt_sha256: str | None,
    ready_receipt_sha256: str | None,
    normal_receipt_sha256: str | None,
    current_c3_phase_receipt: Callable[[], str],
) -> AF227NativeFileSide:
    """Use exact existing AF227 native file effects, not a second actor."""
    try:
        from aifordable_api.af227_e8_native_custody import (
            E8NativeCustodyReader,
            E8NativeFixedHostFileSide,
        )
        from aifordable_api.af227_e8_native_files import E8NativeFiles
    except ImportError as exc:
        raise NativeManagerUnproved("original AF227 native file side unavailable") from exc
    if type(files) is E8NativeFiles and type(reader) is E8NativeCustodyReader:
        side_type = E8NativeFixedHostFileSide
    else:
        try:
            from aifordable_api.af227_d1_native import (
                D1NativeCustodyReader,
                D1NativeFiles,
                D1NativeFixedHostFileSide,
            )
        except ImportError as exc:
            raise NativeManagerUnproved("AF227 D1 native file side unavailable") from exc
        if type(files) is not D1NativeFiles or type(reader) is not D1NativeCustodyReader:
            raise NativeManagerUnproved("AF227 native actor/reader family mismatch")
        side_type = D1NativeFixedHostFileSide
    if getattr(reader, "_actor", None) is not files:
        raise NativeManagerUnproved("AF227 native reader differs from file actor")
    _af227_native_profile_hashes(reader)
    return side_type(
        files, reader, operation, original_receipt_sha256,
        held_receipt_sha256, ready_receipt_sha256, normal_receipt_sha256,
        current_c3_phase_receipt=current_c3_phase_receipt,
    )


@dataclass(slots=True)
class _GuardedEffect:
    request: Request
    guard: PhaseGuard
    host: object
    open: bool = True


_RUNNING_NATIVE: ContextVar[_GuardedEffect | None] = ContextVar(
    "runner-mcp-af227-current-native-guard", default=None,
)


class _NativePreparationStage(StrEnum):
    """Fixed, non-sensitive failure stage; never derived from an exception."""

    START_EXECUTOR_HOLD = "af227-held-start-executor-hold"
    START_EXECUTOR_EXCEPTION = "af227-held-start-executor-exception"
    START_MANAGER_READBACK = "af227-held-manager-observation-unproved"
    START_DISK_READBACK = "af227-held-custody-observation-unproved"
    START_LOADED_READBACK = "af227-held-loaded-owner-observation-unproved"
    READY_PRECONDITION = "af227-ready-precondition-unproved"
    HELD_READBACK = "af227-held-poststart-observation-unproved"
    JIT_GUARD = "af227-ready-jit-guard-unproved"
    READY_FILE_EFFECT = "af227-ready-file-effect-unproved"
    READY_RECEIPT = "af227-ready-receipt-unproved"
    READY_READBACK = "af227-ready-postwrite-readback-unproved"


class _NativePreparationFailure(NativeManagerUnproved):
    """Typed HOLD evidence without propagating host paths or exception text."""

    def __init__(self, stage: _NativePreparationStage):
        if type(stage) is not _NativePreparationStage:
            raise ValueError("unrecognized native preparation stage")
        self.stage = stage
        super().__init__("native preparation stage unproved")


class GuardedAF227PhaseAuthority:
    """Only propagate F35's authentic JIT guard to the individual native effects.

    Delegates execute_once in full: it neither creates a receipt nor a lease.
    Context is synchronous and invalidated on return; no detached mutations.
    """

    def __init__(self, authority: AuthenticatedC3PhaseAuthority, host: object):
        self._authority = authority
        self._host = host

    def execute_retained_original_n_once(
        self, request: RetainedNativeNRequest,
        action: Callable[[PhaseGuard], Outcome],
    ) -> Outcome:
        """Delegate ONLY to F35's real original event15->16->17 JIT owner.

        No ordinary execute_once path, fabricated historical Held lineage or
        fallback Fabric authority can grant this effect.
        """
        if (
            type(self._host) is not AF227RetainedNormalFixedHost
            or type(request) is not RetainedNativeNRequest
            or request.binding != self._host._binding
            or self._authority is not self._host._f35
            or not callable(action)
        ):
            raise NativeManagerUnproved("original F35 retained N authority unavailable")
        predecessor = self._authority.retained_original_n_predecessor_readonly()
        if predecessor != self._host._retained_predecessor:
            raise NativeManagerUnproved("original F35 N predecessor changed")

        def guarded(guard: PhaseGuard) -> Outcome:
            scope = _GuardedEffect(request=request, guard=guard, host=self._host)
            token = _RUNNING_NATIVE.set(scope)
            try:
                return action(guard)
            finally:
                scope.open = False
                _RUNNING_NATIVE.reset(token)

        return self._authority.execute_retained_original_n_once(
            predecessor=predecessor, request=request, action=guarded,
        )

    def execute_once(
        self, request: Request, action: Callable[[PhaseGuard], Outcome],
    ) -> Outcome:
        def guarded(guard: PhaseGuard) -> Outcome:
            scope = _GuardedEffect(request=request, guard=guard, host=self._host)
            token = _RUNNING_NATIVE.set(scope)
            try:
                try:
                    result = action(guard)
                except Exception:  # F35 retains its existing HOLD
                    if request.phase is Phase.START_CANDIDATE:
                        _LOG.warning(
                            "AF227_NATIVE_HOLD_STAGE=%s",
                            _NativePreparationStage.START_EXECUTOR_EXCEPTION.value,
                        )
                    raise
                if (
                    type(result) is Outcome
                    and request.phase is Phase.START_CANDIDATE
                    and result.state == "HOLD" and result.attempted is True
                ):
                    _LOG.warning(
                        "AF227_NATIVE_HOLD_STAGE=%s",
                        _NativePreparationStage.START_EXECUTOR_HOLD.value,
                    )
                # Stage the *next* immutable profile under the existing
                # admitted prior phase, after its actual process postcondition
                # and before F35 seals that phase. Both receipts are inode-
                # bound only after AF227's real owner-native filesystem write.
                if (
                    type(result) is Outcome and result.state == "OBSERVED"
                    and result.attempted is True and result.after is not None
                ):
                    try:
                        if (
                            request.phase is Phase.START_CANDIDATE
                            and request.binding.promotion is None
                        ):
                            self._host._stage_ready_after_held(result.after)
                        elif request.phase is Phase.START_READY_CANDIDATE:
                            self._host._stage_normal_after_ready(result.after)
                    except _NativePreparationFailure as exc:
                        # F35's current owner authority retains a generic HOLD
                        # journal result. Publish only this fixed stage to the
                        # already existing process log for independent diagnosis;
                        # never log the underlying exception, paths or values.
                        _LOG.warning("AF227_NATIVE_HOLD_STAGE=%s", exc.stage.value)
                        return Outcome("HOLD", exc.stage.value, True)
                    except Exception:  # noqa: BLE001 - possibly durable native effect
                        return Outcome(
                            "HOLD", "next-native-profile-preparation-unproved", True,
                        )
                return result
            finally:
                scope.open = False
                _RUNNING_NATIVE.reset(token)

        return self._authority.execute_once(request, guarded)


def native_policy_digest(sample: OwnerSystemdSample) -> str:
    """Actual effective manager policy, independent of selected disk profile."""
    if (
        type(sample) is not OwnerSystemdSample
        or sample.effective_restart not in ("no", "on-failure")
        or type(sample.force_restart_empty) is not bool
    ):
        raise NativeManagerUnproved("effective systemd restart policy unproved")
    canonical = (
        "systemd:effective-restart-policy/v1\n"
        f"Restart={sample.effective_restart}\n"
        f"RestartForceExitStatusEmpty={int(sample.force_restart_empty)}\n"
    )
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


def _receipt(result: object, expected_disk: str) -> str:
    sha = getattr(result, "receipt_sha256", None)
    if not _sha(sha) or getattr(result, "disk", None) != expected_disk:
        raise NativeManagerUnproved("native AF227 file effect receipt unproved")
    return sha


@dataclass(frozen=True, slots=True)
class RetainedNormalNativeBinding:
    """Original F35 fifth-N owner binding WITHOUT invented historical Held PID.

    Not an ordinary Binding: original_generation/PromotionLineage cannot be
    reconstructed after the fifth P-HOLD. This class is owner-local only.
    """

    operation: str
    owner: str
    fence: int
    topology_revision: str
    plan_digest: str
    target: str
    manager: str
    original: Release
    candidate: Release
    promotion: Promotion
    receipt_digest: str


@dataclass(frozen=True, slots=True)
class RetainedNativeNRequest:
    """The F35-original one-shot N request, never a regular Phase Request."""

    binding: RetainedNormalNativeBinding
    phase: Phase
    expected_before: Observation


class AF227OwnerFixedHost(FixedHost):
    """One fixed original API role across an admitted M/P/N/C3 operation.

    The files/custody/loaded readers and exact binding are installed by the
    private original owner. Reader interfaces do NOT grant authorization; the
    F35 execute_once guard and original reader's native proof both must pass.
    """

    def __init__(
        self, *, binding: Binding, manager: OriginalOwnerUserSystemd,
        files: AF227NativeFiles, custody: AF227NativeCustodyReader,
        loaded: AF227LoadedOwnerReader,
        normal_profile: NormalPolicyProfile | None,
        authority: AuthenticatedC3PhaseAuthority,
        side_factory: AF227SideFactory = bind_existing_af227_file_side,
        legacy_original: AF227LegacyOriginalReader | None = None,
        original_git_source_pin: AF227OriginalGitSourcePin | None = None,
    ):
        if (
            type(binding) is not Binding
            or type(manager) is not OriginalOwnerUserSystemd
            or (normal_profile is not None and type(normal_profile) is not NormalPolicyProfile)
            or not callable(side_factory)
            or not callable(getattr(custody, "inspect_state", None))
            or not callable(getattr(loaded, "inspect_loaded", None))
            or (legacy_original is not None
                and not callable(getattr(legacy_original, "inspect_original", None)))
            or (original_git_source_pin is not None and (
                type(original_git_source_pin) is not AF227OriginalGitSourcePin
                or type(original_git_source_pin.git_commit) is not str
                or len(original_git_source_pin.git_commit) != 40
                or any(c not in _HEX for c in original_git_source_pin.git_commit)
                or not _sha(original_git_source_pin.source_manifest_sha256)
                or not _sha(original_git_source_pin.installed_record_sha256)
                or original_git_source_pin.source_manifest_sha256
                != binding.original.artifact_digest
                or legacy_original is None
            ))
        ):
            raise ValueError("original fixed host owner binding unavailable")
        self._binding = binding
        self._manager = manager
        self._files = files
        self._custody = custody
        self._loaded = loaded
        self._legacy_original = legacy_original
        self._original_git_source_pin = original_git_source_pin
        self._normal_profile = normal_profile
        # The P->N pending-reload witness is available only after the actual
        # native Normal pending receipt was sealed through the existing
        # bind_prepared_normal_profile proof, never from constructor input.
        self._normal_profile_sealed = False
        self._f35 = authority
        self._side_factory = side_factory
        self._held_sha: str | None = None
        self._ready_sha: str | None = None
        self._normal_sha: str | None = None
        self._side: AF227NativeFileSide | None = None

    def executor_authority(self) -> GuardedAF227PhaseAuthority:
        """Pass this wrapper as authority= to the UNMODIFIED executor."""
        return GuardedAF227PhaseAuthority(self._f35, self)

    def observed_phase_receipt(self, request: Request, outcome: Outcome) -> str:
        """Fetch ONLY the genuine F35 last OBSERVED journal record SHA.

        Call immediately after the admitted Held/Ready/P executor phase
        returns, BEFORE the next reservation or a one-way promotion rebind.
        This is distinct from the AF227 native pending-file receipt. The
        original F35 owner independently validates its own pinned journal,
        current SQL claim, original actor/exclusions and exact request.
        """
        if (
            type(request) is not Request
            or request.binding != self._binding
            or request.phase not in (
                Phase.START_CANDIDATE,
                Phase.START_READY_CANDIDATE,
                Phase.PUBLISH_NORMAL_POLICY,
            )
            or type(outcome) is not Outcome
            or outcome.state != "OBSERVED"
            or outcome.reason != "phase-postcondition-proved"
            or outcome.attempted is not True
            or type(outcome.after) is not Observation
        ):
            raise NativeManagerUnproved("authenticated observed F35 phase unavailable")
        first, second = self.observe(), self.observe()
        if first != outcome.after or second != first:
            raise NativeManagerUnproved("F35 phase outcome differs from native readback")
        receipt = self._f35.observed_phase_receipt(request)
        if not _sha(receipt) or receipt in (
            self._binding.receipt_digest,
            self._held_sha, self._ready_sha, self._normal_sha,
        ):
            raise NativeManagerUnproved("F35 durable owner phase receipt unproved")
        return receipt

    def _phase(self, *allowed: Phase) -> Request:
        active = _RUNNING_NATIVE.get()
        if (
            active is None or active.open is not True or active.host is not self
            or type(active.request) is not Request
            or active.request.binding != self._binding
            or active.request.phase not in allowed
        ):
            raise NativeManagerUnproved("native effect outside exact F35 phase")
        if active.guard.revalidate(active.request) is not None:
            raise NativeManagerUnproved("original JIT guard rejected native effect")
        return active.request

    def _c3_receipt(self) -> str:
        request = self._phase(Phase.RESTORE_ORIGINAL_AFTER_P)
        receipt = self._f35.current_c3_phase_receipt(request)
        if not _sha(receipt):
            raise NativeManagerUnproved("authentic F35 current C3 receipt unavailable")
        return receipt

    def _disk(self) -> AF227NativeDiskObservation:
        disk = self._custody.inspect_state(self._binding.operation)
        if (
            type(disk) is not AF227NativeDiskObservation
            or disk.operation != self._binding.operation
            or disk.profile not in ("original", "held", "ready", "normal")
            or not _sha(disk.selector_digest)
            or type(disk.custody) is not CustodyProof
            or type(disk.custody.state) is not CustodyState
            or not _sha(disk.custody.receipt_digest)
            or any(
                receipt is not None and not _sha(receipt)
                for receipt in (
                    disk.held_receipt_sha256, disk.ready_receipt_sha256,
                    disk.normal_receipt_sha256,
                )
            )
        ):
            raise NativeManagerUnproved("native AF227 file and custody readback unavailable")
        binding = self._binding
        match disk.profile:
            case "original":
                expected = binding.original.selector_digest
            case "held":
                expected = binding.candidate.selector_digest
            case "ready":
                if binding.promotion is None:
                    raise NativeManagerUnproved("native ready profile unbound")
                expected = binding.promotion.ready.selector_digest
            case "normal":
                if self._normal_profile is None:
                    raise NativeManagerUnproved("Normal profile not sealed after native preparation")
                expected = self._normal_profile.release.selector_digest
        if expected is not None and disk.selector_digest != expected:
            raise NativeManagerUnproved("native selected profile digest differs from plan")
        if disk.profile == "original":
            expected_state = (CustodyState.ORIGINAL, CustodyState.PREPARED)
            expected_receipt = binding.receipt_digest
        elif disk.profile == "held":
            expected_state = (CustodyState.CANDIDATE,)
            expected_receipt = binding.receipt_digest
        elif disk.profile == "ready":
            expected_state = (CustodyState.CANDIDATE,)
            expected_receipt = binding.promotion.receipt_digest
        else:
            if self._normal_profile is None:
                raise NativeManagerUnproved("Normal retained native phase not yet sealed")
            expected_state = (CustodyState.CANDIDATE,)
            expected_receipt = self._normal_profile.custody_receipt_digest
        if (
            disk.custody.state not in expected_state
            or disk.custody.receipt_digest != expected_receipt
        ):
            raise NativeManagerUnproved("native owner-retained custody digest mismatch")
        # Only the AF227 reader may reconcile its already-durable P receipt
        # across an executor restart; never infer it from current disk bytes.
        if disk.held_receipt_sha256 is not None:
            self._held_sha = disk.held_receipt_sha256
        if disk.ready_receipt_sha256 is not None:
            self._ready_sha = disk.ready_receipt_sha256
        if disk.normal_receipt_sha256 is not None:
            self._normal_sha = disk.normal_receipt_sha256
        return disk

    @staticmethod
    def _log_start_observation_failure(stage: _NativePreparationStage) -> None:
        """Observe which native boundary failed, never its private error data."""
        active = _RUNNING_NATIVE.get()
        if (
            active is not None and active.open is True
            and active.request.phase is Phase.START_CANDIDATE
        ):
            _LOG.warning("AF227_NATIVE_OBSERVATION_STAGE=%s", stage.value)

    def _inspect_loaded_pending_normal(
        self, manager: OwnerSystemdSample, disk: AF227NativeDiskObservation,
    ) -> AF227LoadedOwnerObservation:
        """Only AF227 D1's sealed P/Normal disk can admit the loaded Ready code.

        A published Normal file can make systemd NeedDaemonReload true while
        its already-loaded Ready process continues with Restart=no. This is a
        *read-only* witness, never an authorization for P replay, N or SQL.
        The real AF227 owner reader still proves loaded wheel, RECORD, process
        generation and all HTTP attestation headers.
        """
        try:
            from aifordable_api.af227_d1_native import D1NativeCustodyReader, D1NativeFiles
            from aifordable_api.af227_loaded_owner import AF227ActualLoadedOwnerReader
        except ImportError as exc:
            raise NativeManagerUnproved("AF227 D1 pending-reload owner unavailable") from exc
        profile = self._normal_profile
        promotion = self._binding.promotion
        if (
            disk.profile != "normal"
            or type(self._files) is not D1NativeFiles
            or type(self._custody) is not AF227VerifiedCustodyAdapter
            or type(self._custody.native_reader) is not D1NativeCustodyReader
            or getattr(self._custody.native_reader, "_actor", None) is not self._files
            or type(self._loaded) is not AF227ActualLoadedOwnerReader
            or self._normal_profile_sealed is not True
            or type(profile) is not NormalPolicyProfile
            or type(promotion) is not Promotion
            or profile.release.artifact_digest != promotion.ready.artifact_digest
            or not _sha(self._normal_sha)
            or not _sha(self._ready_sha)
            or disk.normal_receipt_sha256 != profile.custody_receipt_digest
            or disk.normal_receipt_sha256 != self._normal_sha
            or disk.ready_receipt_sha256 != promotion.receipt_digest
            or disk.ready_receipt_sha256 != self._ready_sha
            or disk.custody != CustodyProof(
                CustodyState.CANDIDATE, profile.custody_receipt_digest,
            )
            or type(manager) is not OwnerSystemdSample
            or manager.state != "active"
            or manager.listener != "owned"
            or manager.cgroup_empty is not False
            or manager.unit_loaded is not True
            or type(manager.generation) is not Generation
            or manager.need_daemon_reload is not True
            or manager.effective_restart != "no"
            or manager.force_restart_empty is not True
            or profile.normal_force_restart_empty is not True
            or manager.pending_jobs != 0
            or native_policy_digest(manager) != profile.maintenance_policy_digest
        ):
            raise NativeManagerUnproved("genuine D1 P-pending Normal profile unproved")
        actual = self._loaded.inspect_loaded(
            manager.generation, published_normal_pending_reload=True,
        )
        if (
            type(actual) is not AF227LoadedOwnerObservation
            or actual.generation != manager.generation
            or actual.artifact_digest != profile.release.artifact_digest
            or actual.readiness != "ready"
        ):
            raise NativeManagerUnproved("D1 P-pending Ready loaded code unproved")
        # Independent post-loaded-readback stability is mandatory: the AF227
        # owner reader already double-checks its process/header/RECORD proof.
        if self._manager.observe() != manager or self._disk() != disk:
            raise NativeManagerUnproved("D1 Normal pending-reload evidence drifted")
        return actual

    def observe(self) -> Observation:
        try:
            manager = self._manager.observe()
        except Exception:  # Preserve original refusal semantics
            self._log_start_observation_failure(
                _NativePreparationStage.START_MANAGER_READBACK,
            )
            raise
        try:
            disk = self._disk()
        except Exception:  # Preserve original refusal semantics
            self._log_start_observation_failure(
                _NativePreparationStage.START_DISK_READBACK,
            )
            raise
        if manager.state == "active":
            if type(manager.generation) is not Generation:
                raise NativeManagerUnproved("active process generation missing")
            if disk.profile == "original" and self._legacy_original is not None:
                # Only the retained Original may be admitted without newer
                # in-process identity headers. This is NOT a loaded-code claim.
                # Never route Held/Ready/Normal through this compatibility port.
                original = self._legacy_original.inspect_original(manager.generation)
                if type(original) is AF227LegacyOriginalObservation:
                    # Existing historical *wheel* contract, unchanged.
                    if (
                        self._original_git_source_pin is not None
                        or original.generation != manager.generation
                        or original.installed_wheel_sha256
                        != self._binding.original.artifact_digest
                        or not _sha(original.installed_wheel_sha256)
                        or original.readiness != "ready"
                        or original.evidence_scope
                        != "legacy-original-process-wheel-record/v1"
                    ):
                        raise NativeManagerUnproved("legacy Original wheel evidence unproved")
                    artifact = original.installed_wheel_sha256
                elif type(original) is AF227LegacyOriginalGitSourceObservation:
                    # Git-installed Original has NO original wheel. Do not
                    # reinterpret an installed RECORD as a fictional wheel.
                    pin = self._original_git_source_pin
                    if (
                        type(pin) is not AF227OriginalGitSourcePin
                        or original.generation != manager.generation
                        or original.git_commit != pin.git_commit
                        or original.source_manifest_sha256 != pin.source_manifest_sha256
                        or original.installed_record_sha256 != pin.installed_record_sha256
                        or original.source_manifest_sha256
                        != self._binding.original.artifact_digest
                        or original.readiness != "ready"
                        or original.evidence_scope
                        != "legacy-original-process-git-source-record/v1"
                    ):
                        raise NativeManagerUnproved("legacy Original Git/RECORD evidence unproved")
                    artifact = original.source_manifest_sha256
                else:
                    raise NativeManagerUnproved("legacy Original evidence type unproved")
                if self._manager.observe() != manager or self._disk() != disk:
                    raise NativeManagerUnproved("legacy Original manager/custody drift")
                readiness = "ready"
            else:
                # New candidates ALWAYS require actual imported code/origin
                # measurement; missing headers never fall back to disk identity.
                try:
                    if disk.profile == "normal" and manager.need_daemon_reload is True:
                        actual = self._inspect_loaded_pending_normal(manager, disk)
                    else:
                        actual = self._loaded.inspect_loaded(manager.generation)
                except Exception:  # Preserve original owner witness refusal
                    self._log_start_observation_failure(
                        _NativePreparationStage.START_LOADED_READBACK,
                    )
                    raise
                if (
                    type(actual) is not AF227LoadedOwnerObservation
                    or actual.generation != manager.generation
                    or not _sha(actual.artifact_digest)
                    or actual.readiness not in ("held", "ready")
                ):
                    self._log_start_observation_failure(
                        _NativePreparationStage.START_LOADED_READBACK,
                    )
                    raise NativeManagerUnproved("actual loaded e8 code not verified")
                artifact = actual.artifact_digest
                readiness = actual.readiness
        else:
            artifact = None
            readiness = "not-running"
        return Observation(
            target=self._binding.target,
            manager=self._binding.manager,
            boot=manager.boot,
            selector_digest=disk.selector_digest,
            generation=manager.generation,
            artifact_digest=artifact,
            listener=manager.listener,
            cgroup_empty=manager.cgroup_empty,
            pending_jobs=manager.pending_jobs,
            unit_loaded=manager.unit_loaded,
            state=manager.state,
            readiness=readiness,
            need_daemon_reload=manager.need_daemon_reload,
            custody=disk.custody,
        )

    def generation_absent(self, generation: Generation) -> bool:
        return self._manager.generation_absent(generation)

    def observe_policy(self) -> PolicySample:
        # Separate manager policy sample from the independently validated file
        # selector. Re-read actual process and policy around this sample.
        before = self._manager.observe()
        observation = self.observe()
        after = self._manager.observe()
        if before != after:
            raise NativeManagerUnproved("effective systemd policy drift")
        return PolicySample(
            observation=observation,
            effective_restart=after.effective_restart,
            force_restart_empty=after.force_restart_empty,
            restart_count=after.restart_count,
            policy_digest=native_policy_digest(after),
        )

    def _expected_native_profile_hash(self, role: str) -> str:
        """Keep E8 pins, or require the exact AF227 D1 actor's sealed bytes.

        Existing isolated file-double tests retain the original E8 fallback;
        an owner-bound D1 actor MUST carry its matched native custody reader.
        """
        if role not in ("ready", "normal"):
            raise NativeManagerUnproved("native role is not a promotion profile")
        if type(self._custody) is AF227VerifiedCustodyAdapter:
            reader = self._custody.native_reader
            if getattr(reader, "_actor", None) is not self._files:
                raise NativeManagerUnproved("native profile reader/file actor mismatch")
            hashes = _af227_native_profile_hashes(reader)
            return hashes[1 if role == "ready" else 2]
        try:
            from aifordable_api import af227_e8_native_files as e8
            expected = e8.READY_HASH if role == "ready" else e8.NORMAL_HASH
        except (ImportError, AttributeError) as exc:
            raise NativeManagerUnproved("AF227 historical native profile unavailable") from exc
        # Without an authenticated native adapter, only the former E8 source
        # predicate is permitted. No D1 transition can use this fallback.
        try:
            from aifordable_api.af227_d1_native import D1NativeFiles
        except ImportError:
            D1NativeFiles = None
        if D1NativeFiles is not None and type(self._files) is D1NativeFiles:
            raise NativeManagerUnproved("D1 native profile reader unavailable")
        return expected

    def _build_side(self) -> AF227NativeFileSide:
        if not _sha(self._held_sha):
            raise NativeManagerUnproved("durable AF227 Held receipt unavailable")
        reader = getattr(self._custody, "native_reader", None)
        return self._side_factory(
            files=self._files, reader=reader,
            operation=self._binding.operation,
            original_receipt_sha256=self._binding.receipt_digest,
            held_receipt_sha256=self._held_sha,
            ready_receipt_sha256=self._ready_sha,
            normal_receipt_sha256=self._normal_sha,
            current_c3_phase_receipt=self._c3_receipt,
        )

    def select_candidate(self) -> None:
        self._phase(Phase.START_CANDIDATE)
        staged = self._files.prepare_held(self._binding.operation)
        self._held_sha = _receipt(staged, "HELD_PENDING")
        self._side = self._build_side()
        self._phase(Phase.START_CANDIDATE)
        self._side.select_candidate()

    def _ready_preparation_guard(self) -> None:
        """Same F35 JIT check, classified without exposing owner internals."""
        try:
            self._phase(Phase.START_CANDIDATE)
        except Exception:  # noqa: BLE001 - owner guard may contain secrets
            raise _NativePreparationFailure(_NativePreparationStage.JIT_GUARD) from None

    def _stage_ready_after_held(self, expected_held: Observation) -> None:
        """Stage true Ready inode under original Held-start F35 reservation.

        No future Ready receipt can be prebound before this actual file write.
        The Held process, listener and manager MUST remain stable with the
        pending Ready sidecar; changes retain durable HOLD. Failure stages
        are fixed, non-sensitive codes; no underlying exception is published.
        """
        self._ready_preparation_guard()
        if (
            self._binding.promotion is not None
            or not _sha(self._held_sha) or self._ready_sha is not None
        ):
            raise _NativePreparationFailure(
                _NativePreparationStage.READY_PRECONDITION,
            )
        # Recheck ONLY observations up to three times within the existing
        # F35 guard; never retry the start or a native file write.
        for _ in range(3):
            self._ready_preparation_guard()
            try:
                first, second = self.observe(), self.observe()
            except Exception:  # noqa: BLE001 - bounded read-only verification
                first = second = None
            if first == expected_held and second == first:
                break
        else:
            raise _NativePreparationFailure(
                _NativePreparationStage.HELD_READBACK,
            )
        self._ready_preparation_guard()
        try:
            staged = self._files.prepare_ready_from_held(
                self._binding.operation, self._held_sha,
            )
        except Exception:  # noqa: BLE001 - may already have native effects
            raise _NativePreparationFailure(
                _NativePreparationStage.READY_FILE_EFFECT,
            ) from None
        try:
            self._ready_sha = _receipt(staged, "HELD_ACTIVE_READY_PENDING")
        except Exception:  # noqa: BLE001 - native receipt may be partial
            raise _NativePreparationFailure(
                _NativePreparationStage.READY_RECEIPT,
            ) from None
        self._ready_preparation_guard()
        try:
            after, readback = self.observe(), self.observe()
            verified = (
                after == expected_held and readback == after
                and self._disk().ready_receipt_sha256 == self._ready_sha
            )
        except Exception:  # noqa: BLE001 - only postwrite readback
            verified = False
        if not verified:
            raise _NativePreparationFailure(
                _NativePreparationStage.READY_READBACK,
            )

    def bind_prepared_promotion(
        self, promotion: Promotion, *, previous: Outcome,
    ) -> Binding:
        """One-way private binding after F35's durable Held-start observation.

        The following executor phases keep the SAME F35 operation/plan/fence,
        but now include the *real* Ready receipt created after Held start.
        This does not grant a phase or mutate systemd/files itself.
        """
        if (
            self._binding.promotion is not None
            or type(promotion) is not Promotion
            or type(previous) is not Outcome
            or previous.state != "OBSERVED"
            or previous.reason != "phase-postcondition-proved"
            or previous.attempted is not True
            or not _sha(self._ready_sha)
            or promotion.receipt_digest != self._ready_sha
            or promotion.ready.artifact_digest != self._binding.candidate.artifact_digest
        ):
            raise NativeManagerUnproved("real native Ready promotion receipt mismatch")
        if promotion.ready.selector_digest != self._expected_native_profile_hash("ready"):
            raise NativeManagerUnproved("Ready promotion not bound to AF native profile")
        observed, readback = self.observe(), self.observe()
        if (
            observed != previous.after or readback != observed
            or observed.selector_digest != self._binding.candidate.selector_digest
            or observed.state != "active" or observed.readiness != "held"
            or self._disk().ready_receipt_sha256 != self._ready_sha
        ):
            raise NativeManagerUnproved("original Held/Ready preparation drifted")
        binding = replace(self._binding, promotion=promotion)
        self._binding = binding
        return binding

    def select_ready_candidate(self) -> None:
        self._phase(Phase.START_READY_CANDIDATE)
        if (
            not (_sha(self._held_sha) and _sha(self._ready_sha))
            or self._binding.promotion is None
            or self._binding.promotion.receipt_digest != self._ready_sha
            or self._disk().ready_receipt_sha256 != self._ready_sha
        ):
            raise NativeManagerUnproved("genuine pre-staged Ready receipt unavailable")
        self._side = self._build_side()
        self._phase(Phase.START_READY_CANDIDATE)
        self._side.select_ready_candidate()

    def select_original(self) -> None:
        self._phase(Phase.RESTORE_ORIGINAL)
        self._side = self._build_side()
        self._phase(Phase.RESTORE_ORIGINAL)
        self._side.select_original()

    def _stage_normal_after_ready(self, expected_ready: Observation) -> None:
        """Effectful Normal preparation under the original Ready JIT callback.

        P needs the *actual* inode-bound Normal receipt BEFORE its admission.
        The two Ready snapshots must remain identical before and after the
        preparation, otherwise the original F35 phase ends in durable HOLD.
        """
        self._phase(Phase.START_READY_CANDIDATE)
        if not _sha(self._ready_sha) or self._normal_sha is not None:
            raise NativeManagerUnproved("Ready receipt missing or Normal already prepared")
        first, second = self.observe(), self.observe()
        if first != expected_ready or second != first:
            raise NativeManagerUnproved("original Ready process/preimage not independently stable")
        self._phase(Phase.START_READY_CANDIDATE)
        staged = self._files.prepare_normal(
            self._binding.operation, self._ready_sha,
            self._binding.receipt_digest,
        )
        self._normal_sha = _receipt(staged, "READY_ACTIVE_NORMAL_PENDING")
        self._phase(Phase.START_READY_CANDIDATE)
        after, readback = self.observe(), self.observe()
        if after != expected_ready or readback != after:
            raise NativeManagerUnproved("prepared Normal altered Ready process/manager")

    def bind_prepared_normal_profile(self, profile: NormalPolicyProfile) -> None:
        """Admit ONLY already native-prepared Normal before constructing P plan.

        After F35 persisted the true Ready OBSERVED receipt, the owner may
        bind this profile, but it cannot supply an unrelated Normal digest.
        It is not an execution permit; P still needs a new F35 phase.
        """
        if (
            type(profile) is not NormalPolicyProfile
            or self._normal_profile is not None
            or not _sha(self._normal_sha)
            or profile.custody_receipt_digest != self._normal_sha
            or self._binding.promotion is None
            or profile.release.artifact_digest
            != self._binding.promotion.ready.artifact_digest
        ):
            raise NativeManagerUnproved("native prepared Normal plan receipt mismatch")
        if profile.release.selector_digest != self._expected_native_profile_hash("normal"):
            raise NativeManagerUnproved("Normal selector differs from AF227 immutable bytes")
        self._normal_profile = profile
        snapshot, readback = self._disk(), self._disk()
        if (
            snapshot != readback or snapshot.profile != "ready"
            or snapshot.normal_receipt_sha256 != self._normal_sha
        ):
            self._normal_profile = None
            raise NativeManagerUnproved("actual native Normal pending identity unproved")
        self._normal_profile_sealed = True

    def prepared_normal_receipt_sha256(self) -> str:
        """Only the F35-authenticated owner may bind this actual durable SHA to P."""
        if not _sha(self._normal_sha):
            raise NativeManagerUnproved("authenticated Normal preparation not completed")
        return self._normal_sha

    def publish_normal_policy(self) -> None:
        self._phase(Phase.PUBLISH_NORMAL_POLICY)
        if not (_sha(self._ready_sha) and _sha(self._normal_sha)):
            raise NativeManagerUnproved("P requires previously prepared native Normal receipt")
        self._side = self._build_side()
        self._phase(Phase.PUBLISH_NORMAL_POLICY)
        self._side.publish_normal_policy()

    def recover_published_normal(self) -> None:
        self._phase(Phase.RESTORE_ORIGINAL_AFTER_P)
        self._side = self._build_side()
        self._phase(Phase.RESTORE_ORIGINAL_AFTER_P)
        self._side.recover_published_normal()

    def stop(self) -> None:
        self._phase(
            Phase.STOP_ORIGINAL, Phase.STOP_CANDIDATE,
            Phase.STOP_HELD_FOR_PROMOTION, Phase.STOP_READY_CANDIDATE,
            Phase.STOP_PUBLISHED_NORMAL,
        )
        self._manager.stop()

    def reload_manager(self) -> None:
        self._phase(
            Phase.START_CANDIDATE, Phase.START_READY_CANDIDATE,
            Phase.RESTORE_ORIGINAL, Phase.CONFIRM_NORMAL_POLICY,
            Phase.RESTORE_ORIGINAL_AFTER_P,
        )
        self._manager.reload_manager()

    def start(self) -> None:
        self._phase(
            Phase.START_CANDIDATE, Phase.START_READY_CANDIDATE,
            Phase.RESTORE_ORIGINAL, Phase.RESTORE_ORIGINAL_AFTER_P,
        )
        self._manager.start()



class AF227RetainedNormalFixedHost(AF227OwnerFixedHost):
    """Owner-reattested Native Normal disk with the SAME original F35 N guard.

    A retained fifth has no trustworthy historical Held Generation in memory.
    This restricted host has no generic P/start/stop capability. Its inherited
    readbacks reuse the genuine AF227 Native and loaded-code readers, while
    ONLY the existing bounded executor can call its guarded manager reload.
    """

    def __init__(self) -> None:
        raise NativeManagerUnproved("retained original host requires F35 binding")

    @classmethod
    def bind_original_pending_n(
        cls, *, authority: object,
    ) -> AF227RetainedNormalFixedHost:
        """Read-only authenticated event15 and native P preimage, then bind.

        The original ManualSingleHostAPIAuthority alone authenticates journal,
        SQL CLAIMED, CI exclusions and original flock. The F35 owner provides
        its already sealed AF227 v4 source; this function never imports an
        arbitrary module, invents a retired PID or performs daemon-reload.
        """
        try:
            from aifordable_api.af227_d1_native import (
                D1_HELD_SHA256,
                D1_NORMAL_SHA256,
                D1_READY_SHA256,
                D1_WHEEL,
                D1NativeCustodyReader,
                D1NativeFiles,
            )
            from aifordable_api.af227_loaded_owner import AF227ActualLoadedOwnerReader
            from runner_fabric.f35_d1_original_loaded import (
                _OLD_SOURCE_MANIFEST,
                RetainedD1NormalPBinding,
            )
            from runner_fabric.f35_manual_single_host import (
                ManualSingleHostAPIAuthority,
                ManualSQLClaim,
                RetainedOriginalNPredecessor,
            )
        except ImportError as exc:
            raise NativeManagerUnproved("retained original owner source unavailable") from exc
        if type(authority) is not ManualSingleHostAPIAuthority:
            raise NativeManagerUnproved("original F35 owner authority unavailable")
        owner = authority._owner
        scope = authority.scope
        claim = authority._claim
        if (
            getattr(owner, "host", None) is not None
            or type(claim) is not ManualSQLClaim
            or getattr(authority, "_lock_fd", None) is None
        ):
            raise NativeManagerUnproved("original F35 host already bound or unclaimed")
        # This is NOT a caller-selected evidence object. The genuine original
        # F35 authority mints it while re-attesting its journal and SQL/CI.
        predecessor = authority.retained_original_n_predecessor_readonly()
        bound = getattr(owner, "_retained_p_binding", None)
        if (
            type(predecessor) is not RetainedOriginalNPredecessor
            or type(bound) is not RetainedD1NormalPBinding
            or type(owner.files) is not D1NativeFiles
            or type(bound.manager) is not OriginalOwnerUserSystemd
            or type(bound.reader) is not AF227ActualLoadedOwnerReader
            or type(bound.generation) is not Generation
            or predecessor.operation != scope.operation
            or predecessor.live_generation != (
                bound.generation.boot, bound.generation.pid,
                bound.generation.start_ticks,
            )
            or bound.loaded_observation != AF227LoadedOwnerObservation(
                bound.generation, D1_WHEEL, "ready",
            )
            or not _sha(bound.original_native_receipt_sha256)
        ):
            raise NativeManagerUnproved("original F35 Native and loaded D1 binding differs")
        native = D1NativeCustodyReader.for_original_owner(owner.files)
        custody = AF227VerifiedCustodyAdapter(
            native,
            original_receipt_sha256=bound.original_native_receipt_sha256,
        )
        disk, again = (
            custody.inspect_state(scope.operation),
            custody.inspect_state(scope.operation),
        )
        before, readback = bound.manager.observe(), bound.manager.observe()
        if (
            disk != again or disk.profile != "normal"
            or disk.ready_receipt_sha256 != predecessor.native_ready_receipt_sha256
            or disk.normal_receipt_sha256 != predecessor.native_normal_receipt_sha256
            or disk.selector_digest != D1_NORMAL_SHA256
            or disk.custody != CustodyProof(
                CustodyState.CANDIDATE, predecessor.native_normal_receipt_sha256,
            )
            or before != readback or before.generation != bound.generation
            or before.state != "active" or before.listener != "owned"
            or before.cgroup_empty is not False or before.unit_loaded is not True
            or before.pending_jobs != 0 or before.need_daemon_reload is not True
            or before.effective_restart != "no"
            or before.force_restart_empty is not True
        ):
            raise NativeManagerUnproved("original F35 actual Native Normal P not stable")
        # Derive profile/policy from independently pinned original bytes,
        # actual AF227 custody and the genuine systemd manager readback.
        binding = RetainedNormalNativeBinding(
            operation=scope.operation, owner=scope.owner, fence=claim.generation,
            topology_revision=scope.topology_revision,
            plan_digest=scope.plan_digest, target=scope.target,
            manager="aifordable-control-api.service",
            original=Release(bound.native_observation.selector_digest, _OLD_SOURCE_MANIFEST),
            candidate=Release(D1_HELD_SHA256, D1_WHEEL),
            promotion=Promotion(
                Release(D1_READY_SHA256, D1_WHEEL),
                predecessor.native_ready_receipt_sha256,
            ),
            receipt_digest=bound.original_native_receipt_sha256,
        )
        profile = NormalPolicyProfile(
            release=Release(D1_NORMAL_SHA256, D1_WHEEL),
            custody_receipt_digest=predecessor.native_normal_receipt_sha256,
            maintenance_policy_digest=native_policy_digest(before),
            normal_policy_digest=native_policy_digest(
                replace(before, effective_restart="on-failure", need_daemon_reload=False),
            ),
            normal_force_restart_empty=True,
        )
        self = object.__new__(cls)
        self._binding = binding
        self._manager = bound.manager
        self._files = owner.files
        self._custody = custody
        self._loaded = bound.reader
        self._legacy_original = None
        self._original_git_source_pin = None
        self._normal_profile = profile
        self._normal_profile_sealed = False
        self._f35 = authority
        self._side_factory = bind_existing_af227_file_side
        self._held_sha = disk.held_receipt_sha256
        self._ready_sha = disk.ready_receipt_sha256
        self._normal_sha = disk.normal_receipt_sha256
        self._side = None
        self._retained_predecessor = predecessor
        # Only the already-authorized F35 event15 AND two independent native
        # readbacks permit this *observation* seal, never a normal P permit.
        self._normal_profile_sealed = True
        try:
            first, second = self.observe_policy(), self.observe_policy()
            if (
                first != second or first.observation.generation != bound.generation
                or first.observation.selector_digest != D1_NORMAL_SHA256
                or first.observation.readiness != "ready"
                or first.observation.need_daemon_reload is not True
                or first.policy_digest != profile.maintenance_policy_digest
                or authority.retained_original_n_predecessor_readonly()
                != predecessor
            ):
                raise NativeManagerUnproved("retained original D1 host preimage changed")
            owner.host = self  # In-memory only; the F35 owner remains authoritative.
            if authority.retained_original_n_predecessor_readonly() != predecessor:
                raise NativeManagerUnproved("retained original owner changed after bind")
        except Exception:
            owner.host = None
            self._normal_profile_sealed = False
            raise
        return self

    def retained_n_request(self) -> RetainedNativeNRequest:
        """Owner-current request for N; not an authority or a replayable token."""
        if (
            self._f35._owner.host is not self
            or self._f35.retained_original_n_predecessor_readonly()
            != self._retained_predecessor
        ):
            raise NativeManagerUnproved("original F35 retained N custody unavailable")
        first, second = self.observe_policy(), self.observe_policy()
        if first != second or first.observation.need_daemon_reload is not True:
            raise NativeManagerUnproved("original retained N preimage changed")
        return RetainedNativeNRequest(
            self._binding, Phase.CONFIRM_NORMAL_POLICY, first.observation,
        )

    def reload_manager(self) -> None:
        """Only the currently admitted ORIGINAL F35 event16 guarded callback."""
        active = _RUNNING_NATIVE.get()
        if (
            active is None or active.open is not True or active.host is not self
            or type(active.request) is not RetainedNativeNRequest
            or active.request.binding != self._binding
            or active.request.phase is not Phase.CONFIRM_NORMAL_POLICY
            or active.guard.revalidate(active.request) is not None
        ):
            raise NativeManagerUnproved("retained F35 N without original reservation")
        self._manager.reload_manager()
