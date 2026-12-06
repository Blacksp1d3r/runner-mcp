"""#341: original A7 transaction-finalizer registration, source-only fail closed.

The synthetic registrar and callbacks are inert mocks: no genuine owner issuer,
A7 COMMITTED, SQL result/ACK, service activation, database or update is tested.
"""
from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from runner_mcp.server import _register_original_owner_finalizer


class OwnerCommitRegistrationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.registrar = Mock(return_value=True)
        self.finalize = Mock()
        self.manager = SimpleNamespace(
            finalize_original_committed_activation=self.finalize
        )
        self.activation = Mock()
        self.target_reader = Mock()
        self.committed_reader = Mock()

    def _register(self, **overrides: object) -> None:
        values = {
            "registrar": self.registrar,
            "manager": self.manager,
            "retain_activation_baseline": True,
            "activation_scheduler": self.activation,
            "target_reader": self.target_reader,
            "committed_reader": self.committed_reader,
        }
        values.update(overrides)
        _register_original_owner_finalizer(**values)

    def test_absent_owner_registrar_does_not_expose_finalization(self) -> None:
        self._register(registrar=None, retain_activation_baseline=False)
        self.registrar.assert_not_called()
        self.finalize.assert_not_called()

    def test_complete_port_registers_exact_existing_manager_method_only(self) -> None:
        self._register()
        self.registrar.assert_called_once_with(self.finalize)
        self.finalize.assert_not_called()
        self.target_reader.assert_not_called()
        self.committed_reader.assert_not_called()
        self.activation.assert_not_called()

    def test_owner_registrar_must_ack_exact_success(self) -> None:
        for missing_ack in (None, False, 1, "true", {}, []):
            self.registrar.reset_mock(return_value=True)
            self.registrar.return_value = missing_ack
            with self.subTest(result=missing_ack):
                with self.assertRaisesRegex(ValueError, "registration unconfirmed"):
                    self._register()
                self.registrar.assert_called_once_with(self.finalize)
                self.finalize.assert_not_called()

    def test_partial_or_malformed_owner_port_is_denied_before_registration(self) -> None:
        invalid_cases = (
            {"retain_activation_baseline": False},
            {"activation_scheduler": None},
            {"target_reader": None},
            {"committed_reader": None},
            {"registrar": "untrusted-string"},
            {"activation_scheduler": "not-callable"},
            {"target_reader": "not-callable"},
            {"committed_reader": "not-callable"},
        )
        for invalid in invalid_cases:
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(ValueError, "registration incomplete"):
                    self._register(**invalid)
                self.registrar.assert_not_called()
                self.finalize.assert_not_called()


if __name__ == "__main__":
    unittest.main()
