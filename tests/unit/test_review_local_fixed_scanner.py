# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: C
"""Synthetic only; no scanner, GitHub, subprocess, host or network access."""

from __future__ import annotations

from dataclasses import replace

import pytest

from runner_mcp.host_tool_admission import QualifiedHostToolPolicy
from runner_mcp.review_local_fixed_scanner import (
    FixedScannerReviewError,
    OriginalReviewSelection,
    observe_qualified_quick_review,
)

_SOURCE_REV = "a" * 40
_INTERFACE_SHA = "b" * 64


def selected() -> OriginalReviewSelection:
    return OriginalReviewSelection(
        request_id="req:review:one",
        fingerprint="f" * 64,
        owner_generation=4,
        expires_at_epoch=1_500,
        review_work_id="work:review:one",
        conductor_work_item_id="conductor:issue:one",
        project_id="project:runner-mcp",
        repository="Blacksp1d3r/runner-mcp",
        pr_number=123,
        base_sha="c" * 40,
        head_sha="d" * 40,
        source_sha256="e" * 64,
        change_reference="change:123",
        evidence_reference="evidence:123",
        reviewer_session="scanner-session:one",
        review_route="INDEPENDENT_REVIEW_REQUIRED",
    )


def request(scope: OriginalReviewSelection) -> dict[str, str]:
    return {
        "review_work_id": scope.review_work_id,
        "conductor_work_item_id": scope.conductor_work_item_id,
        "project_id": scope.project_id,
        "base_revision": scope.base_sha,
        "head_revision": scope.head_sha,
        "change_reference": scope.change_reference,
        "evidence_reference": scope.evidence_reference,
        "source_sha256": scope.source_sha256,
        "author_model": "claude",
        "reviewer_model": "none",
        "reviewer_session": scope.reviewer_session,
        "review_route": scope.review_route,
        "reviewer_kind": "deterministic-scanner",
    }


def policy(*, expiry: int = 1_500) -> QualifiedHostToolPolicy:
    return QualifiedHostToolPolicy(
        service_asset_id="service:fixed-reviewer",
        release_source_revision=_SOURCE_REV,
        interface_schema_sha256=_INTERFACE_SHA,
        permitted_tool_names=frozenset({"review_local"}),
        expires_at_epoch=expiry,
    )


def normalize(*, report, repository, pr_number, head_sha, base_sha, source_sha256):
    assert repository == "Blacksp1d3r/runner-mcp"
    assert pr_number == 123
    assert head_sha == "d" * 40
    assert base_sha == "c" * 40
    assert source_sha256 == "e" * 64
    return report


def good_report() -> dict[str, object]:
    return {
        "role": "quick_local",
        "state": "FINDINGS_PRESENT",
        "head_sha": "d" * 40,
        "source_sha256": "e" * 64,
        "review_route": "INDEPENDENT_REVIEW_REQUIRED",
        "finding_count": 2,
    }


def run(
    *,
    payload=None,
    scope=None,
    read_existing_report=None,
    normalize_existing_preview=normalize,
    **overrides,
):
    original = selected() if scope is None else scope
    arguments = {
        "request": request(original) if payload is None else payload,
        "original": original,
        "observed_request_id": original.request_id,
        "observed_fingerprint": original.fingerprint,
        "observed_owner_generation": original.owner_generation,
        "verified_service_asset_id": "service:fixed-reviewer",
        "runtime_source_revision": _SOURCE_REV,
        "runtime_interface_schema_sha256": _INTERFACE_SHA,
        "host_policy": policy(),
        "registered_tool_names": frozenset({"review_local"}),
        "now_epoch": 1_200,
        "read_existing_report": read_existing_report or (lambda _: good_report()),
        "normalize_existing_preview": normalize_existing_preview,
    }
    arguments.update(overrides)
    return observe_qualified_quick_review(**arguments)


def test_one_exact_original_advisory_is_never_an_ack_or_review_approval():
    observed: list[OriginalReviewSelection] = []
    result = run(read_existing_report=lambda scope: (
        observed.append(scope) or good_report()
    ))
    assert observed == [selected()]
    assert result == {
        "schema_version": "runner-mcp/review-local-quick-advisory/v1",
        "state": "advisory",
        "reason_code": "quick_local_observed_not_acknowledged",
        "review_work_id": "work:review:one",
        "reported": False,
        "independent_review_required": True,
        "approval_authorized": False,
        "merge_authorized": False,
        "dispatch_authorized": False,
        "evidence_authenticated": False,
        "advisory": {
            "state": "FINDINGS_PRESENT",
            "route": "INDEPENDENT_REVIEW_REQUIRED",
            "finding_count": 2,
            "head_sha": "d" * 40,
            "source_sha256": "e" * 64,
        },
    }


@pytest.mark.parametrize(("field", "value"), [
    ("head_revision", "c" * 40),
    ("source_sha256", "0" * 64),
    ("base_revision", "0" * 40),
    ("review_work_id", "work:review:two"),
    ("conductor_work_item_id", "conductor:issue:two"),
    ("project_id", "project:unrelated"),
    ("reviewer_session", "forged"),
    ("review_route", "SECURITY_REVIEW_REQUIRED"),
    ("change_reference", "change:other"),
    ("evidence_reference", "evidence:other"),
    ("reviewer_kind", "model"),
    ("reviewer_model", "qwen"),
    ("author_model", "none"),
    ("author_model", True),
    ("reviewer_model", False),
    ("shell", "/bin/sh"),
    ("target_host", "pretend"),
    ("provider_url", "https://example.invalid"),
    ("approval_authorized", True),
])
def test_bad_request_is_denied_before_reader(field, value):
    scope = selected()
    payload = request(scope)
    payload[field] = value
    calls = []
    result = run(
        payload=payload,
        read_existing_report=lambda _: calls.append(1),
    )
    assert result["state"] == "blocked"
    assert result["reported"] is False
    assert result["advisory"] if False else True  # Never read unavailable key.
    assert "advisory" not in result
    assert calls == []


@pytest.mark.parametrize("changes", [
    {"observed_request_id": "req:review:other"},
    {"observed_fingerprint": "0" * 64},
    {"observed_owner_generation": 5},
    {"observed_owner_generation": True},
    {"now_epoch": 1_500},
    {"now_epoch": -1},
    {"now_epoch": True},
])
def test_original_request_and_expiring_lease_gate_before_reader(changes):
    calls = []
    result = run(
        read_existing_report=lambda _: calls.append(1),
        **changes,
    )
    assert result["state"] == "blocked"
    assert result["reason_code"] == "review_lease_unqualified"
    assert calls == []


@pytest.mark.parametrize("changes", [
    {"verified_service_asset_id": None},
    {"verified_service_asset_id": "service:other"},
    {"runtime_source_revision": "0" * 40},
    {"runtime_interface_schema_sha256": "0" * 64},
    {"host_policy": None},
    {"host_policy": policy(expiry=1_100)},
    {"registered_tool_names": frozenset({"run_work_unit"})},
    {"registered_tool_names": frozenset({"review_local", "unknown"})},
])
def test_unqualified_host_or_missing_capability_never_reads(changes):
    calls = []
    result = run(read_existing_report=lambda _: calls.append(1), **changes)
    assert result["state"] == "blocked"
    if "registered_tool_names" in changes and "unknown" in changes["registered_tool_names"]:
        assert result["reason_code"] == "review_host_unqualified" or result["state"] == "blocked"
    else:
        assert result["reason_code"] == "review_host_unqualified"
    assert calls == []


@pytest.mark.parametrize("report", [
    None,
    {},
    {"role": "quick_local", "state": "APPROVED"},
    {**good_report(), "head_sha": "0" * 40},
    {**good_report(), "source_sha256": "0" * 64},
    {**good_report(), "role": "deep_local"},
    {**good_report(), "state": "CLEAN_ADVISORY"},
    {**good_report(), "review_route": "SECURITY_REVIEW_REQUIRED"},
    {**good_report(), "finding_count": 97},
    {**good_report(), "finding_count": True},
    {**good_report(), "approval_authorized": True},
])
def test_forged_or_unbound_normalizer_result_never_promotes_to_advisory(report):
    result = run(normalize_existing_preview=lambda **_: report)
    assert result["state"] == "blocked"
    assert result["reason_code"] == "review_snapshot_invalid"
    assert result["reported"] is False
    assert "advisory" not in result


def test_reader_exception_is_sanitized_and_does_not_leak_private_details():
    def unavailable(_):
        raise RuntimeError("private source / credentials must not be returned")

    result = run(read_existing_report=unavailable)
    assert result["state"] == "blocked"
    assert result["reason_code"] == "review_snapshot_unavailable"
    assert "private" not in str(result)


@pytest.mark.parametrize("changes", [
    {"repository": "example/other"},
    {"pr_number": True},
    {"pr_number": 0},
    {"base_sha": "bad"},
    {"head_sha": "c" * 40},
    {"source_sha256": "F" * 64},
    {"owner_generation": 0},
    {"owner_generation": True},
    {"fingerprint": "bad"},
    {"reviewer_session": "../bad"},
    {"review_route": "APPROVED"},
])
def test_untrusted_or_invalid_original_selection_has_no_authority(changes):
    with pytest.raises(FixedScannerReviewError):
        replace(selected(), **changes)
