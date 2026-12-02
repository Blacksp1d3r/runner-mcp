# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: C
"""Private, bounded *observation* adapter for an already-installed quick reviewer.

This is NOT a second scanner, scheduler, process actuator, network bridge,
Agent Bus issuer, approval engine or MCP tool. It may be assembled only by
the existing original-host first-party owner after independent identity,
process/source, admission and durable lease qualification. Its dataclasses
and callback arguments are NOT signatures, credentials or such proof.

The injected reader observes the existing local scanner's report. The injected
normalizer must be Fabric's existing quick preview normalizer, not a second
copy of its source/triage rules. No argv, path, host or provider comes from
the review request. A successful read is advisory and never a durable ACK.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from .host_tool_admission import (
    HostToolPolicyError,
    QualifiedHostToolPolicy,
    evaluate_host_tool_admission,
)

_SCHEMA = "runner-mcp/review-local-quick-advisory/v1"
_REPOSITORIES = frozenset({
    "Blacksp1d3r/Runner-Fabric",
    "Blacksp1d3r/runner-mcp",
})
_MODELS = frozenset({"chatgpt", "claude", "qwen"})
_ROUTES = frozenset({
    "INDEPENDENT_REVIEW_REQUIRED",
    "SECURITY_REVIEW_REQUIRED",
})
_REQUEST_FIELDS = frozenset({
    "review_work_id", "conductor_work_item_id", "project_id",
    "base_revision", "head_revision", "change_reference",
    "evidence_reference", "source_sha256", "author_model",
    "reviewer_model", "reviewer_session", "review_route",
    "reviewer_kind",
})
_ADVISORY_FIELDS = frozenset({
    "role", "state", "head_sha", "source_sha256",
    "review_route", "finding_count",
})
_ID = re.compile(r"[a-z][a-z0-9._:-]{0,127}\Z")
_REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}\Z")
_SHA = re.compile(r"[0-9a-f]{40}\Z")
_DIGEST = re.compile(r"[0-9a-f]{64}\Z")


class FixedScannerReviewError(ValueError):
    """Invalid *structural* original-owner selection, not an authority grant."""


@dataclass(frozen=True, slots=True)
class OriginalReviewSelection:
    """Owner-selected work and snapshot; independently attested OUTSIDE here."""

    request_id: str
    fingerprint: str
    owner_generation: int
    expires_at_epoch: int
    review_work_id: str
    conductor_work_item_id: str
    project_id: str
    repository: str
    pr_number: int
    base_sha: str
    head_sha: str
    source_sha256: str
    change_reference: str
    evidence_reference: str
    author_model: str
    reviewer_session: str
    review_route: str

    def __post_init__(self) -> None:
        if (
            any(
                type(value) is not str or _ID.fullmatch(value) is None
                for value in (
                    self.request_id, self.review_work_id,
                    self.conductor_work_item_id, self.project_id,
                    self.reviewer_session,
                )
            )
            or type(self.fingerprint) is not str
            or _DIGEST.fullmatch(self.fingerprint) is None
            or type(self.owner_generation) is not int
            or self.owner_generation <= 0
            or type(self.expires_at_epoch) is not int
            or self.expires_at_epoch <= 0
            or type(self.repository) is not str
            or self.repository not in _REPOSITORIES
            or type(self.pr_number) is not int
            or not 1 <= self.pr_number <= 99_999_999
            or any(
                type(value) is not str or _SHA.fullmatch(value) is None
                for value in (self.base_sha, self.head_sha)
            )
            or self.base_sha == self.head_sha
            or type(self.source_sha256) is not str
            or _DIGEST.fullmatch(self.source_sha256) is None
            or any(
                type(value) is not str or _REF.fullmatch(value) is None
                for value in (self.change_reference, self.evidence_reference)
            )
            or type(self.author_model) is not str
            or self.author_model not in _MODELS
            or type(self.review_route) is not str
            or self.review_route not in _ROUTES
        ):
            raise FixedScannerReviewError("original_review_selection_invalid")


def _result(
    work_id: str | None,
    *,
    state: str,
    reason: str,
    advisory: dict[str, object] | None = None,
) -> dict[str, object]:
    result: dict[str, object] = {
        "schema_version": _SCHEMA,
        "state": state,
        "reason_code": reason,
        "review_work_id": work_id,
        "reported": False,
        "independent_review_required": True,
        "approval_authorized": False,
        "merge_authorized": False,
        "dispatch_authorized": False,
        "evidence_authenticated": False,
    }
    if advisory is not None:
        result["advisory"] = advisory
    return result


def observe_qualified_quick_review(
    request: object,
    *,
    original: OriginalReviewSelection | None,
    observed_request_id: object,
    observed_fingerprint: object,
    observed_owner_generation: object,
    verified_service_asset_id: str | None,
    runtime_source_revision: str | None,
    runtime_interface_schema_sha256: str | None,
    host_policy: QualifiedHostToolPolicy | None,
    registered_tool_names: frozenset[str],
    now_epoch: int,
    read_existing_report: Callable[[OriginalReviewSelection], object],
    normalize_existing_preview: Callable[..., object],
) -> dict[str, object]:
    """Observe exactly one owner-bound local report, after existing host admission.

    The real caller must first qualify the original issuer, active host/wheel,
    claim lease/fence and tool list through existing first-party mechanisms.
    Neither an OriginalReviewSelection nor a positive host-policy dataclass
    proves those facts. The result is NEVER runnable, approvable or ACK-able.
    """
    work_id = original.review_work_id if type(original) is OriginalReviewSelection else None
    if (
        type(original) is not OriginalReviewSelection
        or type(request) is not dict
        or set(request) != _REQUEST_FIELDS
        or any(type(key) is not str for key in request)
        or any(type(value) is not str for value in request.values())
    ):
        return _result(work_id, state="blocked", reason="review_request_invalid")

    if (
        request["reviewer_kind"] != "deterministic-scanner"
        or request["reviewer_model"] != "none"
        or request["author_model"] != original.author_model
        or any(
            request[field] != bound
            for field, bound in (
                ("review_work_id", original.review_work_id),
                ("conductor_work_item_id", original.conductor_work_item_id),
                ("project_id", original.project_id),
                ("base_revision", original.base_sha),
                ("head_revision", original.head_sha),
                ("change_reference", original.change_reference),
                ("evidence_reference", original.evidence_reference),
                ("source_sha256", original.source_sha256),
                ("reviewer_session", original.reviewer_session),
                ("review_route", original.review_route),
            )
        )
        or observed_request_id != original.request_id
        or observed_fingerprint != original.fingerprint
        or type(observed_owner_generation) is not int
        or observed_owner_generation != original.owner_generation
        or type(now_epoch) is not int
        or now_epoch < 0
        or now_epoch >= original.expires_at_epoch
    ):
        return _result(original.review_work_id, state="blocked", reason="review_lease_unqualified")

    try:
        admission = evaluate_host_tool_admission(
            "review_local",
            registered_tool_names=registered_tool_names,
            verified_service_asset_id=verified_service_asset_id,
            runtime_source_revision=runtime_source_revision,
            runtime_interface_schema_sha256=runtime_interface_schema_sha256,
            policy=host_policy,
            now_epoch=now_epoch,
        )
    except HostToolPolicyError:
        return _result(original.review_work_id, state="blocked", reason="review_host_unqualified")
    if not admission.allowed:
        return _result(original.review_work_id, state="blocked", reason="review_host_unqualified")

    # The scanner/manifest read is supplied by the existing qualified local
    # provider. Never accept a caller-selected script, file path or endpoint.
    try:
        report = read_existing_report(original)
        normalized = normalize_existing_preview(
            report=report,
            repository=original.repository,
            pr_number=original.pr_number,
            head_sha=original.head_sha,
            base_sha=original.base_sha,
            source_sha256=original.source_sha256,
        )
    except Exception:  # noqa: BLE001 - never disclose a private reader's failure
        return _result(
            original.review_work_id,
            state="blocked", reason="review_snapshot_unavailable",
        )

    if (
        type(normalized) is not dict
        or set(normalized) != _ADVISORY_FIELDS
        or type(normalized["role"]) is not str
        or normalized["role"] != "quick_local"
        or type(normalized["state"]) is not str
        or normalized["state"] not in {"FINDINGS_PRESENT", "CLEAN_ADVISORY"}
        or type(normalized["head_sha"]) is not str
        or normalized["head_sha"] != original.head_sha
        or type(normalized["source_sha256"]) is not str
        or normalized["source_sha256"] != original.source_sha256
        or type(normalized["review_route"]) is not str
        or normalized["review_route"] != original.review_route
        or type(normalized["finding_count"]) is not int
        or not 0 <= normalized["finding_count"] <= 96
        or (
            (normalized["finding_count"] > 0)
            != (normalized["state"] == "FINDINGS_PRESENT")
        )
    ):
        return _result(
            original.review_work_id,
            state="blocked", reason="review_snapshot_invalid",
        )

    advisory = {
        "state": normalized["state"],
        "route": normalized["review_route"],
        "finding_count": normalized["finding_count"],
        "head_sha": original.head_sha,
        "source_sha256": original.source_sha256,
    }
    return _result(
        original.review_work_id,
        state="advisory",
        reason="quick_local_observed_not_acknowledged",
        advisory=advisory,
    )
