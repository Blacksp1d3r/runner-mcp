from __future__ import annotations

from pathlib import Path

import pytest

from runner_mcp.ci_runner_github import (
    CIRunnerGitHubController,
    CIRunnerGitHubError,
)
from runner_mcp.ci_runner_lifecycle import CIRunnerSpec
from runner_mcp.github_mailbox import GitHubApiSession


class FakeSession(GitHubApiSession):
    def __init__(self) -> None:
        super().__init__(token="t" * 40)
        self.calls: list[tuple[str, str, object]] = []
        self.responses: list[object] = []

    def get_json(self, path, *, query=None, allow_not_found=False):
        self.calls.append(("get", path, query))
        return self.responses.pop(0)

    def post_json(self, path, *, payload):
        self.calls.append(("post", path, payload))
        return self.responses.pop(0)

    def put_json(self, path, *, payload):
        self.calls.append(("put", path, payload))
        return self.responses.pop(0)


def spec(tmp_path: Path) -> CIRunnerSpec:
    return CIRunnerSpec(
        alias="aifordable-lab-ci",
        repository="Blacksp1d3r/AIfordable",
        runner_name="aifordable-lab-ci",
        runner_root=tmp_path / "runner",
        work_root=tmp_path / "runner" / "_work",
        labels=("aifordable-ci",),
    )


def runner_payload(*, labels=None):
    return {
        "id": 42,
        "name": "aifordable-lab-ci",
        "status": "online",
        "busy": False,
        "labels": labels
        or [
            {"name": "self-hosted", "type": "read-only"},
            {"name": "Linux", "type": "read-only"},
            {"name": "X64", "type": "read-only"},
            {"name": "aifordable-ci", "type": "custom"},
        ],
    }


def test_status_finds_exact_configured_identity(tmp_path: Path) -> None:
    session = FakeSession()
    session.responses.append({"total_count": 1, "runners": [runner_payload()]})

    result = CIRunnerGitHubController(session).status(spec(tmp_path))

    assert result is not None
    assert result.runner_id == 42
    assert result.online is True
    assert result.busy is False
    assert result.custom_labels == ("aifordable-ci",)
    assert session.calls == [
        (
            "get",
            "/repos/Blacksp1d3r/AIfordable/actions/runners",
            {"per_page": "100"},
        )
    ]


def test_missing_runner_is_not_error(tmp_path: Path) -> None:
    session = FakeSession()
    session.responses.append({"total_count": 0, "runners": []})

    assert CIRunnerGitHubController(session).status(spec(tmp_path)) is None


def test_ambiguous_runner_name_fails_closed(tmp_path: Path) -> None:
    session = FakeSession()
    session.responses.append(
        {"total_count": 2, "runners": [runner_payload(), runner_payload()]}
    )

    with pytest.raises(CIRunnerGitHubError, match="ambiguous"):
        CIRunnerGitHubController(session).status(spec(tmp_path))


@pytest.mark.parametrize("include_first_page_match", [False, True])
def test_incomplete_runner_inventory_fails_before_identity_decision(
    tmp_path: Path,
    include_first_page_match: bool,
) -> None:
    session = FakeSession()
    rows = [{"name": "unrelated"} for _ in range(100)]
    if include_first_page_match:
        rows[0] = runner_payload()
    session.responses.append({"total_count": 101, "runners": rows})

    with pytest.raises(CIRunnerGitHubError, match="incomplete"):
        CIRunnerGitHubController(session).status(spec(tmp_path))

    assert len(session.calls) == 1


@pytest.mark.parametrize("invalid_count", [True, -1, "1", None])
def test_invalid_runner_inventory_count_fails_closed(
    tmp_path: Path,
    invalid_count: object,
) -> None:
    session = FakeSession()
    session.responses.append({"total_count": invalid_count, "runners": []})

    with pytest.raises(CIRunnerGitHubError, match="invalid"):
        CIRunnerGitHubController(session).status(spec(tmp_path))


def test_runner_inventory_count_must_match_received_rows(
    tmp_path: Path,
) -> None:
    session = FakeSession()
    session.responses.append({"total_count": 1, "runners": []})

    with pytest.raises(CIRunnerGitHubError, match="incomplete"):
        CIRunnerGitHubController(session).status(spec(tmp_path))


@pytest.mark.parametrize(
    "malformed",
    [None, 7, {}, {"name": 5}, {"name": ""}],
)
@pytest.mark.parametrize("target_visible", [False, True])
def test_incomplete_identity_rows_cannot_authorize_runner_decision(
    tmp_path: Path,
    malformed: object,
    target_visible: bool,
) -> None:
    session = FakeSession()
    rows = [runner_payload() if target_visible else {"name": "other-runner"}]
    rows.append(malformed)
    session.responses.append({"total_count": len(rows), "runners": rows})

    with pytest.raises(CIRunnerGitHubError, match="inventory item is invalid"):
        CIRunnerGitHubController(session).status(spec(tmp_path))

    assert len(session.calls) == 1


def test_registration_and_remove_tokens_remain_internal(tmp_path: Path) -> None:
    session = FakeSession()
    session.responses.extend(
        [
            {"token": "r" * 40, "expires_at": "private"},
            {"token": "x" * 40, "expires_at": "private"},
        ]
    )
    controller = CIRunnerGitHubController(session)

    registration = controller.create_registration_token(spec(tmp_path))
    removal = controller.create_remove_token(spec(tmp_path))

    assert registration.value == "r" * 40
    assert removal.value == "x" * 40
    assert "r" * 40 not in repr(controller)
    assert session.calls[0][1].endswith("/registration-token")
    assert session.calls[1][1].endswith("/remove-token")


def test_label_control_cannot_exceed_configured_authority(tmp_path: Path) -> None:
    session = FakeSession()
    controller = CIRunnerGitHubController(session)

    with pytest.raises(CIRunnerGitHubError, match="exceed"):
        controller.set_custom_labels(
            spec(tmp_path),
            runner_id=42,
            labels=("production-secret",),
        )

    assert session.calls == []


def test_label_withdrawal_supports_drain_without_process_kill(tmp_path: Path) -> None:
    session = FakeSession()
    session.responses.extend(
        [
            {"total_count": 1, "runners": [runner_payload()]},
            {
                "total_count": 2,
                "labels": [
                    {"name": "self-hosted", "type": "read-only"},
                    {"name": "Linux", "type": "read-only"},
                    {"name": "X64", "type": "read-only"},
                ],
            },
            {
                "total_count": 1,
                "runners": [
                    runner_payload(
                        labels=[
                            {"name": "self-hosted", "type": "read-only"},
                            {"name": "Linux", "type": "read-only"},
                            {"name": "X64", "type": "read-only"},
                        ]
                    )
                ],
            },
        ]
    )

    result = CIRunnerGitHubController(session).set_custom_labels(
        spec(tmp_path),
        runner_id=42,
        labels=(),
    )

    assert result.custom_labels == ()
    assert [call[0] for call in session.calls] == ["get", "put", "get"]
    assert session.calls[1] == (
        "put",
        "/repos/Blacksp1d3r/AIfordable/actions/runners/42/labels",
        {"labels": []},
    )


def test_github_payload_errors_are_bounded(tmp_path: Path) -> None:
    session = FakeSession()
    session.responses.append({"runners": [{"name": "aifordable-lab-ci"}]})

    with pytest.raises(CIRunnerGitHubError, match="invalid"):
        CIRunnerGitHubController(session).status(spec(tmp_path))


@pytest.mark.parametrize("identity", ["missing", "different_id", "ambiguous"])
def test_label_update_refuses_unbound_runner_before_put(
    tmp_path: Path, identity: str
) -> None:
    session = FakeSession()
    rows = []
    if identity == "different_id":
        rows = [{**runner_payload(), "id": 43}]
    elif identity == "ambiguous":
        rows = [runner_payload(), {**runner_payload(), "id": 43}]
    session.responses.append({"total_count": len(rows), "runners": rows})

    with pytest.raises(CIRunnerGitHubError):
        CIRunnerGitHubController(session).set_custom_labels(
            spec(tmp_path), runner_id=42, labels=()
        )

    assert [call[0] for call in session.calls] == ["get"]


@pytest.mark.parametrize("readback", ["old_labels", "different_id", "missing"])
def test_label_update_requires_independent_exact_readback(
    tmp_path: Path, readback: str
) -> None:
    session = FakeSession()
    rows = [runner_payload()]
    if readback == "different_id":
        rows = [{**runner_payload(), "id": 43}]
    elif readback == "missing":
        rows = []
    session.responses.extend(
        [
            {"total_count": 1, "runners": [runner_payload()]},
            {"labels": [{"name": "self-hosted", "type": "read-only"}]},
            {"total_count": len(rows), "runners": rows},
        ]
    )

    with pytest.raises(CIRunnerGitHubError, match="readback|disappeared"):
        CIRunnerGitHubController(session).set_custom_labels(
            spec(tmp_path), runner_id=42, labels=()
        )

    # No automatic retry or compensating provider write after ambiguity.
    assert [call[0] for call in session.calls] == ["get", "put", "get"]


def test_label_restore_requires_confirmed_configured_admission_label(tmp_path: Path) -> None:
    session = FakeSession()
    defaults = [{"name": "self-hosted", "type": "read-only"}]
    session.responses.extend(
        [
            {"total_count": 1, "runners": [runner_payload(labels=defaults)]},
            {"labels": runner_payload()["labels"]},
            {"total_count": 1, "runners": [runner_payload()]},
        ]
    )

    result = CIRunnerGitHubController(session).set_custom_labels(
        spec(tmp_path), runner_id=42, labels=("aifordable-ci",)
    )

    assert result.custom_labels == ("aifordable-ci",)
    assert [call[0] for call in session.calls] == ["get", "put", "get"]
    assert session.calls[1][2] == {"labels": ["aifordable-ci"]}
