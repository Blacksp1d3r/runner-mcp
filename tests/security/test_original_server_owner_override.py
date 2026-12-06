"""#341: exact original owner server ExecStart rollback plan (source-only).

No systemd invocation, owner principal creation, filesystem, or network access.
This planner never grants the release authority or A7 transaction close.
"""
from __future__ import annotations

import hashlib
from dataclasses import replace

import pytest

from runner_mcp import autostart as autostart_module
from runner_mcp.autostart import (
    AutostartError,
    plan_original_server_override_swap,
    original_server_recovery_preimage,
)

OLD = "/home/fixture/.local/share/runner-mcp-releases/0.1.232/bin/runner-mcp"
NEW = "/home/fixture/.local/share/runner-mcp-releases/0.1.241/bin/runner-mcp"
CONFIG = "/home/fixture/.config/runner-mcp"
PORT = 8000


def _override(
    *, quoted: bool = False, quoted_executable: bool | None = None,
) -> bytes:
    if quoted_executable is None:
        quoted_executable = quoted
    exe = f'"{OLD}"' if quoted_executable else OLD
    if quoted:
        exec_line = (
            f'ExecStart={exe} --config-dir "{CONFIG}" '
            + f'"serve" "--host" "127.0.0.1" "--port" "{PORT}"'
        )
    else:
        exec_line = (
            f"ExecStart={exe} --config-dir {CONFIG} "
            + f"serve --host 127.0.0.1 --port {PORT}"
        )
    return (
        "# Original service manager own private override\n"
        "[Service]\n"
        "ExecStart=\n"
        f"{exec_line}\n"
    ).encode()


def _plan(original: bytes, **overrides):
    expected_sha = (
        hashlib.sha256(original).hexdigest()
        if type(original) is bytes
        else "0" * 64
    )
    kwargs = {
        "original_override": original,
        "expected_original_sha256": expected_sha,
        "original_launcher": OLD,
        "candidate_launcher": NEW,
        "expected_config_dir": CONFIG,
        "expected_port": PORT,
    }
    kwargs.update(overrides)
    return plan_original_server_override_swap(**kwargs)


@pytest.mark.parametrize("quoted", [False, True])
@pytest.mark.parametrize("quoted_executable", [False, True])
def test_original_server_plan_is_exact_reversible_bytes_without_host_effects(
    monkeypatch: pytest.MonkeyPatch,
    quoted: bool,
    quoted_executable: bool,
) -> None:
    def forbidden(*args, **kwargs):
        raise AssertionError("owner planner must not execute a service command")

    monkeypatch.setattr(autostart_module.subprocess, "run", forbidden)
    original = _override(quoted=quoted, quoted_executable=quoted_executable)
    plan = _plan(original)
    assert plan.original_override == original
    assert plan.original_sha256 == hashlib.sha256(original).hexdigest()
    assert plan.candidate_sha256 == hashlib.sha256(plan.candidate_override).hexdigest()
    assert plan.candidate_override.count(b"ExecStart=") == 2
    assert plan.candidate_override == original.replace(OLD.encode(), NEW.encode(), 1)
    assert plan.candidate_override.replace(NEW.encode(), OLD.encode(), 1) == original
    assert plan.change_scope == "one_original_server_execstart_executable"
    assert plan.activation_authorized is False
    assert plan.rollback_verified is False


@pytest.mark.parametrize(
    "mutation",
    [
        lambda s: s.replace(b"ExecStart=\n", b""),
        lambda s: s.replace(b"ExecStart=\n", b"ExecStart=\nExecStart=\n"),
        lambda s: s.replace(b"[Service]\n", b"[Install]\n"),
        lambda s: s.replace(b"[Service]\n", b"[Service]\nEnvironment=X=y\n"),
        lambda s: s + b"ExecStart=/bin/sh\n",
        lambda s: s.replace(b" serve ", b" other "),
        lambda s: s.replace(b" --host 127.0.0.1 ", b" --host 0.0.0.0 "),
        lambda s: s.replace(b" --port 8000", b" --port 8001"),
        lambda s: s.replace(b" --config-dir ", b" --config-dir /other --config-dir "),
        lambda s: s.replace(b" serve ", b" serve; reboot "),
        lambda s: s.replace(b"ExecStart=", b"ExecStartPre=", 1),
        lambda s: s[:-1],
        lambda s: s.replace(b"\n", b"\r\n"),
        lambda s: s + b"\x00",
        lambda s: s + b"\xff",
    ],
)
def test_original_server_plan_denies_mutated_override(mutation):
    with pytest.raises(AutostartError, match="original server override plan is unqualified"):
        _plan(mutation(_override()))


@pytest.mark.parametrize(
    "launcher",
    [
        "runner-mcp",
        "/home/fixture/../escape/bin/runner-mcp",
        "/home/fixture//bad/bin/runner-mcp",
        "/home/fixture/bad;reboot/bin/runner-mcp",
        "/home/fixture/$HOME/bin/runner-mcp",
        "/home/fixture/%n/bin/runner-mcp",
        "/home/fixture/x y/bin/runner-mcp",
        "/home/fixture/bin/runner-mcp\nExecStart=/bin/sh",
        "/home/fixture/bin/runner-mcp-other",
    ],
)
def test_original_server_plan_denies_unsafe_candidate(launcher: str) -> None:
    with pytest.raises(AutostartError, match="original server override plan is unqualified"):
        _plan(_override(), candidate_launcher=launcher)


@pytest.mark.parametrize("config", ["../foo", "/home/fixture/../bad", "/home//tmp", "", "/a b", "/a;%n"])
def test_original_server_plan_denies_unsafe_config(config: str) -> None:
    with pytest.raises(AutostartError, match="original server override plan is unqualified"):
        _plan(_override(), expected_config_dir=config)


@pytest.mark.parametrize("port", [0, 65536, -1, True, "8000"])
def test_original_server_plan_denies_unsafe_port(port) -> None:
    with pytest.raises(AutostartError, match="original server override plan is unqualified"):
        _plan(_override(), expected_port=port)


def test_original_server_plan_denies_unpinned_or_equal_launchers() -> None:
    original = _override()
    with pytest.raises(AutostartError, match="original server override plan is unqualified"):
        _plan(original, expected_original_sha256="0" * 64)
    with pytest.raises(AutostartError, match="original server override plan is unqualified"):
        _plan(original, candidate_launcher=OLD)
    with pytest.raises(AutostartError, match="original server override plan is unqualified"):
        _plan(original, original_launcher=NEW)


@pytest.mark.parametrize("value", [b"", b"A" * 8193, None, "wrong type"])
def test_original_server_plan_denies_unbounded_bytes(value) -> None:
    with pytest.raises(AutostartError, match="original server override plan is unqualified"):
        _plan(value)


@pytest.mark.parametrize("quoted", [False, True])
def test_original_owner_recovery_requires_exact_candidate_bytes(quoted: bool) -> None:
    plan = _plan(_override(quoted=quoted))
    assert original_server_recovery_preimage(
        plan=plan, observed_override=plan.candidate_override
    ) == plan.original_override


@pytest.mark.parametrize(
    "observed",
    [
        b"",
        b"bogus",
        b"[Service]\nExecStart=/bin/sh\n",
        _override(),
    ],
)
def test_original_owner_recovery_refuses_stale_or_foreign_generation(
    observed: bytes,
) -> None:
    plan = _plan(_override())
    with pytest.raises(AutostartError, match="original server recovery preimage is unqualified"):
        original_server_recovery_preimage(plan=plan, observed_override=observed)


def test_original_owner_recovery_refuses_mutated_plan_and_digest() -> None:
    plan = _plan(_override())
    mutations = (
        replace(plan, original_sha256="0" * 64),
        replace(plan, candidate_sha256="0" * 64),
        replace(plan, candidate_override=plan.original_override),
        replace(
            plan,
            candidate_override=plan.original_override,
            candidate_sha256=plan.original_sha256,
        ),
        replace(plan, original_override=b"other"),
        replace(plan, change_scope="qualification_override"),
        replace(plan, activation_authorized=True),
        replace(plan, rollback_verified=True),
    )
    for altered in mutations:
        with pytest.raises(
            AutostartError, match="original server recovery preimage is unqualified"
        ):
            original_server_recovery_preimage(
                plan=altered, observed_override=plan.candidate_override
            )
