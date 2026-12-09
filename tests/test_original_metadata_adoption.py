"""Isolated original-owner metadata pair failure tests; no host/prod effects."""
from __future__ import annotations

import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from runner_mcp.original_metadata_adoption import (
    MetadataAdoptionDenied,
    MetadataAdoptionLease,
    adopt_original_metadata_pair,
    recover_interrupted_original_metadata_pair,
)

OLD = 'a' * 40
NEW = 'b' * 40
CONTRACT = {'schema': 1, 'unit': 'original', 'version': 241}


def encoded(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class FakeNativeA7:
    def __init__(self, path, raw1, raw2):
        self.path = path
        self.old = (raw1, raw2)
        self.calls = []
        self.disabled = False
        self.fail_paired = False
        self.fail_guard_after_replace = False
        self.recovery_called = False
        self.pending_recovery = False

    def begin(self, lease):
        self.calls.append('begin')
        if not self.disabled:
            self.pending_recovery = True
        return not self.disabled

    def recovery_pending(self, lease):
        self.calls.append('recovery_pending')
        return self.pending_recovery

    def guard(self, lease):
        self.calls.append('guard')
        if self.fail_guard_after_replace and len(self.calls) >= 5:
            return False
        return not self.disabled

    def paired(self, lease):
        self.calls.append('paired')
        return not self.fail_paired

    def recover(self, lease):
        self.calls.append('recover')
        self.recovery_called = True
        for name, old in zip(
            ['self-update-state.json', 'self-update-compatibility.json'], self.old
        ):
            target = self.path / name
            target.write_bytes(old)
            target.chmod(0o600)
        return True


class PairTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(prefix='mcp341-pair-test-')
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name)
        self.path.chmod(0o700)
        self.s = encoded({'commit': OLD, 'legacy': True})
        self.c = encoded({'schema': 1, 'legacy': 'different'})
        for name, data in zip(
            ['self-update-state.json', 'self-update-compatibility.json'],
            [self.s, self.c],
        ):
            p = self.path / name
            p.write_bytes(data)
            p.chmod(0o600)
        self.lease = MetadataAdoptionLease(
            job_id='1'*32, target_commit=NEW, owner_epoch='epoch:A',
            prior_state_sha256=sha(self.s), prior_compatibility_sha256=sha(self.c),
            next_compatibility_sha256=sha(encoded(CONTRACT)), uid=os.geteuid(),
            owner_hostname=socket.gethostname().split('.', 1)[0],
        )
        self.owner = FakeNativeA7(self.path, self.s, self.c)

    def call(self, **kw):
        return adopt_original_metadata_pair(
            original_owner_config_dir=self.path,
            lease=kw.get('lease', self.lease),
            contract=kw.get('contract', CONTRACT),
            native_a7_owner=kw.get('owner', self.owner),
            independent_active_revision=kw.get('active', NEW),
        )

    def test_normal_paired_with_external_a7_not_committed(self):
        self.call()
        state = json.loads((self.path / 'self-update-state.json').read_bytes())
        self.assertEqual(state['commit'], NEW)
        compatibility = json.loads(
            (self.path / 'self-update-compatibility.json').read_bytes()
        )
        self.assertEqual(compatibility, CONTRACT)
        self.assertIn('paired', self.owner.calls)
        self.assertNotIn('recover', self.owner.calls)
        self.assertEqual(len([p for p in self.path.iterdir() if p.suffix == '.tmp']), 0)

    def test_relative_owner_directory_denied_before_native_begin(self):
        # Same real directory, but supplied through a relative path: not a
        # canonical owner-selected configuration root.
        relative = Path(os.path.relpath(self.path, Path.cwd()))
        self.assertFalse(relative.is_absolute())
        with self.assertRaises(MetadataAdoptionDenied):
            adopt_original_metadata_pair(
                original_owner_config_dir=relative,
                lease=self.lease,
                contract=CONTRACT,
                native_a7_owner=self.owner,
                independent_active_revision=NEW,
            )
        self.assertEqual(self.owner.calls, [])
        self.assertEqual((self.path / 'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path / 'self-update-compatibility.json').read_bytes(), self.c)

    def test_string_owner_directory_denied_before_native_begin(self):
        # Do not silently coerce a caller-selected string into an owner path.
        with self.assertRaises(MetadataAdoptionDenied):
            adopt_original_metadata_pair(
                original_owner_config_dir=str(self.path),
                lease=self.lease,
                contract=CONTRACT,
                native_a7_owner=self.owner,
                independent_active_revision=NEW,
            )
        self.assertEqual(self.owner.calls, [])
        self.assertEqual((self.path / 'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path / 'self-update-compatibility.json').read_bytes(), self.c)

    def test_bad_running_revision_cannot_begin(self):
        with self.assertRaises(MetadataAdoptionDenied):
            self.call(active=OLD)
        self.assertEqual(self.owner.calls, [])

    def test_wrong_service_uid_cannot_begin(self):
        wrong = replace(self.lease, uid=os.geteuid() + 1)
        with self.assertRaises(MetadataAdoptionDenied):
            self.call(lease=wrong)
        self.assertEqual(self.owner.calls, [])

    def test_wrong_old_pin_cannot_begin(self):
        with self.assertRaises(MetadataAdoptionDenied):
            self.call(lease=replace(self.lease, prior_compatibility_sha256='0'*64))
        self.assertEqual(self.owner.calls, [])

    def test_wrong_contract_cannot_begin(self):
        with self.assertRaises(MetadataAdoptionDenied):
            self.call(contract={'schema': 1, 'different': True})
        self.assertEqual(self.owner.calls, [])

    def test_native_begin_denied_keeps_originals(self):
        self.owner.disabled = True
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path/'self-update-compatibility.json').read_bytes(), self.c)

    def test_preexisting_symlink_prevents_adoption(self):
        p = self.path/'self-update-state.json'
        p.unlink()
        p.symlink_to(self.path/'not-present')
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertEqual(self.owner.calls, [])
        self.assertTrue(p.is_symlink())

    def test_preexisting_foreign_temp_unmodified(self):
        p = self.path/'.self-update-state.json.owner-deadbeef.tmp'
        p.write_bytes(b'PRESERVE')
        self.call()
        self.assertEqual(p.read_bytes(), b'PRESERVE')

    def test_open_original_temp_fd_prevents_foreign_inode_reuse(self):
        # Actual Linux filesystem: hold the original opened temp through
        # unlink+foreign replacement, then call real cleanup. Old source
        # returned only a CLOSED (device,inode) pair, not this held descriptor.
        from runner_mcp.original_metadata_adoption import (
            _new_temp,
            _safe_temp_cleanup,
        )

        directory_fd = os.open(self.path, os.O_RDONLY | os.O_DIRECTORY)
        try:
            name, held_fd = _new_temp(directory_fd, 'self-update-state.json', b'ORIGINAL')
            try:
                original = os.fstat(held_fd)
                self.assertEqual(original.st_nlink, 1)
                os.unlink(name, dir_fd=directory_fd)
                replacement = self.path / name
                replacement.write_bytes(b'FOREIGN_REPLACEMENT_MUST_SURVIVE')
                replacement.chmod(0o600)
                self.assertNotEqual(replacement.stat().st_ino, original.st_ino)
                _safe_temp_cleanup(directory_fd, name, held_fd)
                self.assertEqual(replacement.read_bytes(), b'FOREIGN_REPLACEMENT_MUST_SURVIVE')
                self.assertEqual(os.fstat(held_fd).st_nlink, 0)
            finally:
                os.close(held_fd)
        finally:
            os.close(directory_fd)

    def test_own_original_temp_cleanup_removes_only_held_inode(self):
        from runner_mcp.original_metadata_adoption import (
            _new_temp,
            _safe_temp_cleanup,
        )

        directory_fd = os.open(self.path, os.O_RDONLY | os.O_DIRECTORY)
        try:
            name, held_fd = _new_temp(directory_fd, 'self-update-state.json', b'ORIGINAL')
            try:
                self.assertTrue((self.path / name).is_file())
                _safe_temp_cleanup(directory_fd, name, held_fd)
                self.assertFalse((self.path / name).exists())
            finally:
                os.close(held_fd)
        finally:
            os.close(directory_fd)

    def test_normal_pair_closes_all_original_temp_descriptors(self):
        from runner_mcp import original_metadata_adoption as module

        real_new_temp = module._new_temp
        held = []

        def observed_new_temp(*args):
            name, fd = real_new_temp(*args)
            held.append(fd)
            return name, fd

        with patch(
            'runner_mcp.original_metadata_adoption._new_temp',
            side_effect=observed_new_temp,
        ):
            self.call()
        self.assertEqual(len(held), 2)
        for fd in held:
            with self.assertRaises(OSError):
                os.fstat(fd)

    def test_foreign_replacement_during_native_rollback_is_preserved(self):
        # Real rename path with armed disposable native A7 owner. Foreign
        # file replaces second temp after compatibility has been fsynced.
        seen = []

        def guard(_lease):
            seen.append(True)
            if len(seen) == 3:
                temp = next(
                    p for p in self.path.iterdir()
                    if p.name.startswith('.self-update-state.json.owner-')
                    and p.name.endswith('.tmp')
                )
                temp.unlink()
                temp.write_bytes(b'FOREIGN_AFTER_INODE_UNLINK')
                temp.chmod(0o600)
                self.foreign_path = temp
                raise RuntimeError('disposable guard lost after first replace')
            return True

        self.owner.guard = guard
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertTrue(self.owner.recovery_called)
        self.assertEqual(self.foreign_path.read_bytes(), b'FOREIGN_AFTER_INODE_UNLINK')
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path/'self-update-compatibility.json').read_bytes(), self.c)

    def test_foreign_temp_swap_before_first_rename_refused_before_effect(self):
        # The owner-private pathname must still name the ORIGINAL held inode.
        # A foreign replacement must remain untouched, not get promoted.
        calls = [0]
        real_guard = self.owner.guard

        def guard(lease):
            calls[0] += 1
            if calls[0] == 2:
                temp = next(
                    p for p in self.path.iterdir()
                    if p.name.startswith('.self-update-compatibility.json.owner-')
                    and p.name.endswith('.tmp')
                )
                temp.unlink()
                temp.write_bytes(b'FOREIGN_BEFORE_FIRST_RENAME')
                temp.chmod(0o600)
                self.foreign_path = temp
            return real_guard(lease)

        self.owner.guard = guard
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertEqual(calls[0], 2)
        self.assertFalse(self.owner.recovery_called)
        self.assertEqual(
            self.foreign_path.read_bytes(), b'FOREIGN_BEFORE_FIRST_RENAME'
        )
        self.assertEqual((self.path / 'self-update-state.json').read_bytes(), self.s)
        self.assertEqual(
            (self.path / 'self-update-compatibility.json').read_bytes(), self.c
        )

    def test_foreign_temp_swap_before_second_rename_recovers_original_pair(self):
        # After the first fsynced rename, a changed second staging pathname
        # must force the existing native owner to restore BOTH preimages.
        calls = [0]
        real_guard = self.owner.guard

        def guard(lease):
            calls[0] += 1
            if calls[0] == 3:
                temp = next(
                    p for p in self.path.iterdir()
                    if p.name.startswith('.self-update-state.json.owner-')
                    and p.name.endswith('.tmp')
                )
                temp.unlink()
                temp.write_bytes(b'FOREIGN_BEFORE_SECOND_RENAME')
                temp.chmod(0o600)
                self.foreign_path = temp
            return real_guard(lease)

        self.owner.guard = guard
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertTrue(self.owner.recovery_called)
        self.assertEqual(
            self.foreign_path.read_bytes(), b'FOREIGN_BEFORE_SECOND_RENAME'
        )
        self.assertEqual((self.path / 'self-update-state.json').read_bytes(), self.s)
        self.assertEqual(
            (self.path / 'self-update-compatibility.json').read_bytes(), self.c
        )

    def test_guard_deny_before_first_write(self):
        # External owner validates preimages/epoch but withdraws permit before effect.
        original_guard = self.owner.guard
        count = [0]
        def guard(lease):
            count[0] += 1
            return count[0] < 2 and original_guard(lease)
        self.owner.guard = guard
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path/'self-update-compatibility.json').read_bytes(), self.c)
        self.assertNotIn('paired', self.owner.calls)

    def test_guard_revoked_between_writes_calls_native_recover(self):
        guard_counter = [0]
        def guard(_lease):
            guard_counter[0] += 1
            return guard_counter[0] < 3
        self.owner.guard = guard
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertTrue(self.owner.recovery_called)
        self.assertNotIn('paired', self.owner.calls)
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path/'self-update-compatibility.json').read_bytes(), self.c)

    def test_second_replace_failure_invokes_native_recover(self):
        real_replace = os.replace
        counter = [0]
        def replace(src, dst, **kw):
            counter[0] += 1
            if counter[0] == 2:
                raise OSError('injected state-replace failure')
            return real_replace(src, dst, **kw)
        with (
            patch('runner_mcp.original_metadata_adoption.os.replace', side_effect=replace),
            self.assertRaises(MetadataAdoptionDenied),
        ):
            self.call()
        self.assertTrue(self.owner.recovery_called)
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path/'self-update-compatibility.json').read_bytes(), self.c)

    def test_same_commit_modified_staged_state_requires_native_recovery(self):
        # The second native rename can consume an in-place modified staging
        # inode with identical length and the correct commit field. Full
        # owner-authored state bytes, not just commit, must match on readback.
        original_replace = os.replace
        mutations = []

        def replace_with_inplace_change(src, dst, **kw):
            if dst == 'self-update-state.json':
                staged_path = self.path / src
                original = staged_path.read_bytes()
                self.assertIn(b'"installed_at"', original)
                modified = original.replace(b'"installed_at"', b'"installed_ax"')
                self.assertEqual(len(modified), len(original))
                staged_path.write_bytes(modified)
                mutations.append(True)
            return original_replace(src, dst, **kw)

        with (
            patch(
                'runner_mcp.original_metadata_adoption.os.replace',
                side_effect=replace_with_inplace_change,
            ),
            self.assertRaisesRegex(
                MetadataAdoptionDenied, 'metadata post-adoption readback failed'
            ),
        ):
            self.call()
        self.assertEqual(mutations, [True])
        self.assertTrue(self.owner.recovery_called)
        self.assertNotIn('paired', self.owner.calls)
        self.assertEqual((self.path / 'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path / 'self-update-compatibility.json').read_bytes(), self.c)

    def test_paired_failure_invokes_native_recover_and_no_false_success(self):
        self.owner.fail_paired = True
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertTrue(self.owner.recovery_called)
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path/'self-update-compatibility.json').read_bytes(), self.c)

    def test_native_recovery_false_is_not_success(self):
        self.owner.fail_paired = True
        def recover_declines(_lease):
            self.owner.recovery_called = True
            return False
        self.owner.recover = recover_declines
        with self.assertRaisesRegex(
            MetadataAdoptionDenied, 'native recovery not verified'
        ):
            self.call()
        self.assertTrue(self.owner.recovery_called)
        self.assertNotEqual(
            (self.path/'self-update-state.json').read_bytes(), self.s
        )

    def test_native_recovery_true_without_preimage_restoration_is_refused(self):
        self.owner.fail_paired = True
        def recover_lies(_lease):
            self.owner.recovery_called = True
            return True
        self.owner.recover = recover_lies
        with self.assertRaisesRegex(
            MetadataAdoptionDenied, 'native recovery not verified'
        ):
            self.call()
        self.assertTrue(self.owner.recovery_called)
        self.assertNotEqual(
            (self.path/'self-update-compatibility.json').read_bytes(), self.c
        )

    def test_retry_after_success_refused_without_forging_new_baseline(self):
        self.call()
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertEqual(self.owner.calls.count('begin'), 1)

    def test_symlink_config_dir_denied(self):
        alias = self.path.parent/(self.path.name+'-alias')
        alias.symlink_to(self.path, target_is_directory=True)
        self.addCleanup(alias.unlink)
        with self.assertRaises(MetadataAdoptionDenied):
            adopt_original_metadata_pair(
                original_owner_config_dir=alias,
                lease=self.lease,contract=CONTRACT,
                native_a7_owner=self.owner,independent_active_revision=NEW)
        self.assertEqual(self.owner.calls, [])

    def test_external_native_recovery_can_replay_after_abrupt_process_death(self):
        # KeyboardInterrupt is intentionally not an Exception: reproduces abrupt
        # interpreter termination between two independently durable renames.
        count = [0]
        def guard(_lease):
            count[0] += 1
            if count[0] == 3:
                raise KeyboardInterrupt('simulated abrupt death after first rename')
            return True
        self.owner.guard = guard
        with self.assertRaises(KeyboardInterrupt):
            self.call()
        self.assertNotEqual((self.path/'self-update-compatibility.json').read_bytes(), self.c)
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)
        # Original independently armed A7 owns this recovery, not this module.
        self.assertTrue(self.owner.recover(self.lease))
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path/'self-update-compatibility.json').read_bytes(), self.c)


    def reentry(self, **kw):
        return recover_interrupted_original_metadata_pair(
            original_owner_config_dir=kw.get('path', self.path),
            lease=kw.get('lease', self.lease),
            native_a7_owner=kw.get('owner', self.owner),
        )

    def _abort_between_metadata_replacements(self):
        counter = [0]

        def guard(_lease):
            counter[0] += 1
            if counter[0] == 3:
                raise KeyboardInterrupt('simulated death after first rename')
            return True

        self.owner.guard = guard
        with self.assertRaises(KeyboardInterrupt):
            self.call()
        self.assertNotEqual(
            (self.path/'self-update-compatibility.json').read_bytes(), self.c
        )
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)

    def test_native_reentry_recovers_torn_pair_before_next_update(self):
        self._abort_between_metadata_replacements()
        self.assertTrue(self.owner.pending_recovery)
        self.reentry()
        self.assertTrue(self.owner.recovery_called)
        self.assertEqual((self.path/'self-update-state.json').read_bytes(), self.s)
        self.assertEqual((self.path/'self-update-compatibility.json').read_bytes(), self.c)
        self.assertIn('recovery_pending', self.owner.calls)
        self.assertNotIn('paired', self.owner.calls)

    def test_native_reentry_without_native_pending_intent_denied(self):
        with self.assertRaisesRegex(MetadataAdoptionDenied, 'no exact interrupted'):
            self.reentry()
        self.assertFalse(self.owner.recovery_called)

    def test_native_reentry_missing_native_pending_port_denied(self):
        self.owner.recovery_pending = None
        with self.assertRaises(MetadataAdoptionDenied):
            self.reentry()
        self.assertFalse(self.owner.recovery_called)

    def test_native_reentry_native_refusal_keeps_torn_state(self):
        self._abort_between_metadata_replacements()
        self.owner.recover = lambda _lease: False
        with self.assertRaisesRegex(MetadataAdoptionDenied, 'recovery denied'):
            self.reentry()
        self.assertNotEqual(
            (self.path/'self-update-compatibility.json').read_bytes(), self.c
        )

    def test_native_reentry_lying_true_needs_both_original_hashes(self):
        self._abort_between_metadata_replacements()
        self.owner.recover = lambda _lease: True
        with self.assertRaisesRegex(MetadataAdoptionDenied, 'preimages mismatch'):
            self.reentry()
        self.assertNotEqual(
            (self.path/'self-update-compatibility.json').read_bytes(), self.c
        )

    def test_native_reentry_wrong_uid_refused_before_owner(self):
        with self.assertRaises(MetadataAdoptionDenied):
            self.reentry(lease=replace(self.lease, uid=os.geteuid()+1))
        self.assertEqual(self.owner.calls, [])

    def test_native_reentry_symlink_config_denied_before_owner_recovery(self):
        alias = self.path.parent/(self.path.name+'-reentry-link')
        alias.symlink_to(self.path, target_is_directory=True)
        self.addCleanup(alias.unlink)
        self.owner.pending_recovery = True
        with self.assertRaises(MetadataAdoptionDenied):
            self.reentry(path=alias)
        self.assertFalse(self.owner.recovery_called)

    def test_hardlinked_original_preimage_refused_before_native_begin(self):
        os.link(
            self.path/'self-update-state.json',
            self.path/'original-metadata-hardlink',
        )
        with self.assertRaises(MetadataAdoptionDenied):
            self.call()
        self.assertEqual(self.owner.calls, [])


    def test_native_reentry_wrong_original_host_denied_before_owner(self):
        with self.assertRaises(MetadataAdoptionDenied):
            self.reentry(
                lease=replace(self.lease, owner_hostname='wrong-other-host')
            )
        self.assertEqual(self.owner.calls, [])

    def test_adoption_wrong_original_host_denied_before_begin(self):
        with self.assertRaises(MetadataAdoptionDenied):
            self.call(
                lease=replace(self.lease, owner_hostname='wrong-other-host')
            )
        self.assertEqual(self.owner.calls, [])


    def test_fifo_preimage_refused_without_blocking(self):
        # Recovery MUST not hang when an owner-local metadata path changes to
        # a FIFO between lookup and read; isolate regression in a timed child.
        original = self.path / 'self-update-state.json'
        original.unlink()
        os.mkfifo(original, 0o600)
        child = '''
import os
import sys
sys.path.insert(0, sys.argv[1])
from runner_mcp.original_metadata_adoption import (
    MetadataAdoptionDenied, _file_bytes,
)
directory_fd = os.open(sys.argv[2], os.O_RDONLY | os.O_DIRECTORY)
try:
    try:
        _file_bytes(directory_fd, 'self-update-state.json', os.geteuid())
    except MetadataAdoptionDenied:
        print('FIFO_DENIED')
    else:
        raise SystemExit('UNSAFE_FIFO_ACCEPTED')
finally:
    os.close(directory_fd)
'''
        try:
            result = subprocess.run(
                [
                    sys.executable, '-I', '-B', '-c', child,
                    str(Path(__file__).resolve().parents[1] / 'src'),
                    str(self.path),
                ],
                capture_output=True, text=True, timeout=6, check=False,
            )
        except subprocess.TimeoutExpired:
            self.fail('owner metadata preimage FIFO blocked native recovery')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), 'FIFO_DENIED')
        self.assertEqual(self.owner.calls, [])


if __name__ == '__main__':
    unittest.main()
