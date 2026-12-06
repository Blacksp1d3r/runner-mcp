"""#341: CLI owner-port forwarding is private, typed and fail-closed.

Tests use only synthetic, never-called callbacks; they do not prove an original
authenticated machine principal, physical systemd rollback or release authority.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from runner_mcp.active_build_provenance import ActiveBuildOwnerInputs
from runner_mcp.cli import (
    OriginalOwnerServePort,
    build_parser,
    cmd_serve,
    main_from_original_owner,
)
from runner_mcp.onboarding import OnboardingError


class OriginalOwnerServePortTest(unittest.TestCase):
    def setUp(self) -> None:
        self.args = argparse.Namespace(
            config_dir=None,
            host="127.0.0.1",
            port=8000,
            allow_public_bind=False,
            log_level="warning",
        )

    def _invoke(self, port: OriginalOwnerServePort | None = None):
        # No app construction, listener, config, filesystem write or systemd.
        with (
            patch("runner_mcp.cli._config_dir", return_value=Path("/unused")),
            patch(
                "runner_mcp.cli.read_private_runtime",
                return_value=(
                    SimpleNamespace(env_file=Path("/unused/private")),
                    object(),
                    object(),
                ),
            ),
            patch("runner_mcp.cli.load_env_file", return_value={}),
            patch(
                "runner_mcp.cli._self_update_restart_components",
                return_value=frozenset({"server"}),
            ),
            patch("runner_mcp.cli.create_app", return_value=object()) as app,
            patch("runner_mcp.cli.uvicorn.run") as server,
        ):
            result = cmd_serve(self.args, original_owner_port=port)
            server.assert_called_once()
            return result, app.call_args.kwargs

    @staticmethod
    def _synthetic_port() -> OriginalOwnerServePort:
        return OriginalOwnerServePort(
            target_approval_reader=lambda: None,
            committed_activation_reader=lambda: None,
            activation_scheduler=lambda: None,
            finalization_registrar=lambda _finalize: True,
            active_build_owner=ActiveBuildOwnerInputs(
                receipt=Path("/unused/receipt"),
                wheel=Path("/unused/wheel"),
                installed_package=Path("/unused/package"),
                independent_owner_verifier=lambda _challenge: False,
            ),
        )

    def test_normal_serve_is_fail_closed_with_no_inferred_owner(self) -> None:
        result, supplied = self._invoke()
        self.assertEqual(result, 0)
        self.assertIsNone(supplied["self_update_target_owner_reader"])
        self.assertIsNone(supplied["self_update_committed_owner_reader"])
        self.assertIsNone(supplied["self_update_server_activation_scheduler"])
        self.assertIsNone(supplied["self_update_owner_finalization_registrar"])
        self.assertIsNone(supplied["active_build_owner"])
        self.assertFalse(supplied["self_update_retain_activation_baseline"])

    def test_only_explicit_owner_launcher_threads_complete_private_port(self) -> None:
        port = self._synthetic_port()
        result, supplied = self._invoke(port)
        self.assertEqual(result, 0)
        self.assertIs(supplied["self_update_target_owner_reader"], port.target_approval_reader)
        self.assertIs(
            supplied["self_update_committed_owner_reader"],
            port.committed_activation_reader,
        )
        self.assertIs(
            supplied["self_update_server_activation_scheduler"],
            port.activation_scheduler,
        )
        self.assertIs(
            supplied["self_update_owner_finalization_registrar"],
            port.finalization_registrar,
        )
        self.assertIs(supplied["active_build_owner"], port.active_build_owner)
        self.assertTrue(supplied["self_update_retain_activation_baseline"])
        # These synthetic callbacks were passed by identity, not ever invoked.


    def test_original_manager_private_entry_forwards_same_instance_and_argv(self) -> None:
        port = self._synthetic_port()
        with patch("runner_mcp.cli.cmd_serve", return_value=0) as dispatch:
            result = main_from_original_owner(
                [
                    "--config-dir", "/original/private",
                    "serve", "--host", "127.0.0.1", "--port", "8000",
                ],
                original_owner_port=port,
            )
        self.assertEqual(result, 0)
        dispatch.assert_called_once()
        actual_args = dispatch.call_args.args[0]
        self.assertEqual(actual_args.config_dir, "/original/private")
        self.assertEqual(actual_args.host, "127.0.0.1")
        self.assertEqual(actual_args.port, 8000)
        self.assertIs(dispatch.call_args.kwargs["original_owner_port"], port)

    def test_original_manager_private_entry_rejects_non_server_cli(self) -> None:
        port = self._synthetic_port()
        with (
            patch("runner_mcp.cli.cmd_serve") as dispatch,
            self.assertRaisesRegex(OnboardingError, "restricted to serve"),
        ):
            main_from_original_owner(
                ["agent-bus", "status"], original_owner_port=port,
            )
        dispatch.assert_not_called()

    def test_original_manager_private_entry_denies_missing_port_before_parse(self) -> None:
        with (
            patch("runner_mcp.cli.build_parser") as parser,
            self.assertRaisesRegex(OnboardingError, "owner port unavailable"),
        ):
            main_from_original_owner(
                ["serve"], original_owner_port=None,  # type: ignore[arg-type]
            )
        parser.assert_not_called()

    def test_incomplete_private_port_fails_before_runtime_setup(self) -> None:
        port = self._synthetic_port()
        broken = OriginalOwnerServePort(
            target_approval_reader=port.target_approval_reader,
            committed_activation_reader=port.committed_activation_reader,
            activation_scheduler=None,  # type: ignore[arg-type]
            finalization_registrar=port.finalization_registrar,
            active_build_owner=port.active_build_owner,
        )
        with patch("runner_mcp.cli.read_private_runtime") as read:
            with self.assertRaisesRegex(
                OnboardingError, "Original.*owner port"
            ):
                cmd_serve(self.args, original_owner_port=broken)
            read.assert_not_called()

    def test_cli_cannot_claim_owner_authority_via_arguments(self) -> None:
        with (
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as failure,
        ):
            build_parser().parse_args(
                ["serve", "--self-update-target-owner-reader", "forged"]
            )
        self.assertEqual(failure.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
