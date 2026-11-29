# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: F35
"""The concrete owner-local AF227 e8 FILE + native systemd FixedHost composition.

No second updater or phase authority: the existing BoundedMaintenanceExecutor
uses this FixedHost; the existing F35 authority owns the durable reservation.
All effect methods require the *same live* F35 guard. AF227 alone authenticates
current file/inode/custody receipts; no digest is guessed from profile equality.
The module is inert unless explicitly assembled by the original private owner.
"""
from __future__ import annotations

import hashlib
from collections.abc import Callable
from contextvars import ContextVar
from dataclasses import dataclass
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
    Request,
)
from .f35_original_api_native_manager import (
    NativeManagerUnproved,
    OriginalOwnerUserSystemd,
    OwnerSystemdSample,
)

_HEX = frozenset("0123456789abcdef")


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


class AF227NativeFiles(Protocol):
    """Existing AF227 E8NativeFiles methods; no copied implementation here."""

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


class NativeFileEffects(Protocol):
    def publish_normal_policy(self) -> None: ...
    def recover_published_normal(self) -> None: ...


class AF227EffectsFactory(Protocol):
    """Owner-private constructor of the already existing AF227 effects bridge."""

    def __call__(
        self, *, files: AF227NativeFiles, operation: str,
        ready_receipt_sha256: str, normal_receipt_sha256: str,
        original_recovery_sha256: str, current_c3_phase_receipt: Callable[[], str],
    ) -> NativeFileEffects:
        ...


class AuthenticatedC3PhaseAuthority(FabricPhaseAuthority, Protocol):
    def current_c3_phase_receipt(self, request: Request) -> str: ...


def bind_existing_af227_file_effects(
    *, files: AF227NativeFiles, operation: str,
    ready_receipt_sha256: str, normal_receipt_sha256: str,
    original_recovery_sha256: str, current_c3_phase_receipt: Callable[[], str],
) -> NativeFileEffects:
    """Use the actual AF227 V3 classes, loaded only by the private owner.

    This lazy import never vendors, rewrites, mimics, or mutates AF227 code.
    Runner-MCP remains installable without the AIfordable API package.
    """
    try:
        from aifordable_api.af227_e8_native_files import (
            E8FixedHostFileEffects,
            E8NativeFiles,
            E8OwnerFixedHostBinding,
        )
    except ImportError as exc:
        raise NativeManagerUnproved("original AF227 native actor unavailable") from exc
    if type(files) is not E8NativeFiles:
        raise NativeManagerUnproved("AF227 original actor type mismatch")
    binding = E8OwnerFixedHostBinding(
        operation=operation, ready_receipt_sha256=ready_receipt_sha256,
        normal_receipt_sha256=normal_receipt_sha256,
        original_recovery_sha256=original_recovery_sha256,
    )
    return E8FixedHostFileEffects(
        files, binding, current_c3_phase_receipt=current_c3_phase_receipt,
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


class GuardedAF227PhaseAuthority:
    """Only propagate F35's authentic JIT guard to the individual native effects.

    Delegates execute_once in full: it neither creates a receipt nor a lease.
    Context is synchronous and invalidated on return; no detached mutations.
    """

    def __init__(self, authority: AuthenticatedC3PhaseAuthority, host: object):
        self._authority = authority
        self._host = host

    def execute_once(
        self, request: Request, action: Callable[[PhaseGuard], Outcome],
    ) -> Outcome:
        def guarded(guard: PhaseGuard) -> Outcome:
            scope = _GuardedEffect(request=request, guard=guard, host=self._host)
            token = _RUNNING_NATIVE.set(scope)
            try:
                return action(guard)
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
        normal_profile: NormalPolicyProfile,
        authority: AuthenticatedC3PhaseAuthority,
        effects_factory: AF227EffectsFactory = bind_existing_af227_file_effects,
    ):
        if (
            type(binding) is not Binding
            or type(manager) is not OriginalOwnerUserSystemd
            or type(normal_profile) is not NormalPolicyProfile
            or not callable(effects_factory)
            or not callable(getattr(custody, "inspect_state", None))
            or not callable(getattr(loaded, "inspect_loaded", None))
        ):
            raise ValueError("original fixed host owner binding unavailable")
        self._binding = binding
        self._manager = manager
        self._files = files
        self._custody = custody
        self._loaded = loaded
        self._normal_profile = normal_profile
        self._f35 = authority
        self._effects_factory = effects_factory
        self._held_sha: str | None = None
        self._ready_sha: str | None = None
        self._normal_sha: str | None = None
        self._effects: NativeFileEffects | None = None

    def executor_authority(self) -> GuardedAF227PhaseAuthority:
        """Pass this wrapper as authority= to the UNMODIFIED executor."""
        return GuardedAF227PhaseAuthority(self._f35, self)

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

    def observe(self) -> Observation:
        manager = self._manager.observe()
        disk = self._disk()
        if manager.state == "active":
            if type(manager.generation) is not Generation:
                raise NativeManagerUnproved("active process generation missing")
            actual = self._loaded.inspect_loaded(manager.generation)
            if (
                type(actual) is not AF227LoadedOwnerObservation
                or actual.generation != manager.generation
                or not _sha(actual.artifact_digest)
                or actual.readiness not in ("held", "ready")
            ):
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

    def select_candidate(self) -> None:
        self._phase(Phase.START_CANDIDATE)
        staged = self._files.prepare_held(self._binding.operation)
        digest = _receipt(staged, "HELD_PENDING")
        self._phase(Phase.START_CANDIDATE)
        _receipt(
            self._files.publish_held(self._binding.operation, digest),
            "HELD_DISK_NOT_MANAGER_PROVEN",
        )
        self._held_sha = digest

    def select_ready_candidate(self) -> None:
        self._phase(Phase.START_READY_CANDIDATE)
        if not _sha(self._held_sha):
            raise NativeManagerUnproved("retained Held receipt unavailable")
        staged = self._files.prepare_ready_from_held(
            self._binding.operation, self._held_sha,
        )
        digest = _receipt(staged, "HELD_ACTIVE_READY_PENDING")
        self._phase(Phase.START_READY_CANDIDATE)
        _receipt(
            self._files.publish_ready_from_held(self._binding.operation, digest),
            "READY_DISK_NOT_MANAGER_PROVEN",
        )
        self._ready_sha = digest

    def select_original(self) -> None:
        self._phase(Phase.RESTORE_ORIGINAL)
        disk = self._disk()
        if disk.profile == "ready":
            if not _sha(self._ready_sha):
                raise NativeManagerUnproved("pre-P Ready receipt unavailable")
            _receipt(
                self._files.recover_original_before_p(
                    self._binding.operation, self._ready_sha,
                ),
                "ORIGINAL_FILES_RESTORED_MANAGER_UNPROVEN",
            )
        elif disk.profile == "held":
            if not _sha(self._held_sha):
                raise NativeManagerUnproved("pre-P Held receipt unavailable")
            _receipt(
                self._files.recover_original_from_held(
                    self._binding.operation, self._held_sha,
                ),
                "ORIGINAL_FILES_RESTORED_MANAGER_UNPROVEN",
            )
        else:
            raise NativeManagerUnproved("pre-P Original recovery preimage unproved")

    def _build_effects(self) -> NativeFileEffects:
        if not (_sha(self._ready_sha) and _sha(self._normal_sha)):
            raise NativeManagerUnproved("native Ready and Normal receipts unavailable")
        return self._effects_factory(
            files=self._files, operation=self._binding.operation,
            ready_receipt_sha256=self._ready_sha,
            normal_receipt_sha256=self._normal_sha,
            original_recovery_sha256=self._binding.receipt_digest,
            current_c3_phase_receipt=self._c3_receipt,
        )

    def publish_normal_policy(self) -> None:
        self._phase(Phase.PUBLISH_NORMAL_POLICY)
        if not _sha(self._ready_sha):
            raise NativeManagerUnproved("owner native Ready receipt unavailable")
        staged = self._files.prepare_normal(
            self._binding.operation, self._ready_sha,
            self._binding.receipt_digest,
        )
        self._normal_sha = _receipt(staged, "READY_ACTIVE_NORMAL_PENDING")
        # The already implemented AF227 bridge performs true file CAS at P.
        self._effects = self._build_effects()
        self._phase(Phase.PUBLISH_NORMAL_POLICY)
        self._effects.publish_normal_policy()

    def recover_published_normal(self) -> None:
        self._phase(Phase.RESTORE_ORIGINAL_AFTER_P)
        # Do NOT mint or prebind future C3 receipts at P. The AF227 bridge
        # obtains it from F35's live original callback at actual C3 effect.
        if self._effects is None:
            self._effects = self._build_effects()
        self._effects.recover_published_normal()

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
