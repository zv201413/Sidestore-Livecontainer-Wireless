import io
import json
import os
from pathlib import Path
import plistlib
import sys
import tempfile
from types import SimpleNamespace
import unittest
import zipfile
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import desktop


class DesktopWorkerTests(unittest.TestCase):
    def exercise(self, mode, apps, bundle_id='com.kdt.livecontainer', config_overrides=None):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pairing = root / 'Remote.plist'
            pairing.write_bytes(plistlib.dumps({'UDID': 'TESTDEVICE', 'identifier': 'test',
                                                'private_key': b'x', 'public_key': b'y'}))
            signer = root / 'signer'
            signer.touch()
            with zipfile.ZipFile(root / 'LC.ipa', 'w') as archive:
                archive.writestr('Payload/App.app/Info.plist', plistlib.dumps({'CFBundleIdentifier': bundle_id}))
            config = dict(action='install', mode=mode, pairing_file=str(pairing),
                          device_ip='192.0.2.1', email='offline@example.invalid',
                          password='offline-test-password', ipa=str(root / 'LC.ipa'),
                          work_dir=str(root / 'results'), anisette_server='test.invalid')
            config.update(config_overrides or {})
            installed = {'installed': True, 'new_version': '2.0', 'installation_mode': mode}
            backend = AsyncMock(side_effect=[{'apps': apps}, installed])
            with patch('sys.stdin', io.StringIO(json.dumps(config) + '\n')), \
                    patch('desktop.signer_path', return_value=signer), \
                    patch('desktop.emit') as events, \
                    patch('desktop.subprocess.run', return_value=SimpleNamespace(returncode=0)) as sign, \
                    patch('wireless.run', backend), patch('wireless.validate_app'), \
                    patch('wireless.signed_identity', return_value=('test.lc', 'TEAM')), \
                    patch.dict(os.environ, {'EXPECTED_TEAM_ID': 'stale-team'}):
                try:
                    desktop.worker()
                except ValueError as exc:
                    error = exc
                else:
                    error = None
            return error, backend, sign, events

    def test_one_click_upgrade_reads_identity_without_manual_fields(self):
        error, backend, sign, events = self.exercise('upgrade', [{'bundle_id': 'test.lc', 'team_id': 'TEAM'}])
        self.assertIsNone(error)
        installed_args = backend.call_args_list[1].args[0]
        self.assertEqual(installed_args.bundle_id, 'test.lc')
        self.assertEqual(installed_args.team_id, 'TEAM')
        self.assertEqual(installed_args.mode, 'upgrade')
        self.assertEqual(installed_args.port, 0)
        self.assertEqual(sign.call_args.kwargs['env']['EXPECTED_TEAM_ID'], 'TEAM')
        self.assertNotIn('offline-test-password', str(sign.call_args.args))
        self.assertNotIn('offline-test-password', str(events.call_args_list))

    def test_first_install_reads_signed_identity_without_original_team(self):
        error, backend, sign, _ = self.exercise('first-install', [])
        self.assertIsNone(error)
        self.assertNotIn('EXPECTED_TEAM_ID', sign.call_args.kwargs['env'])
        installed_args = backend.call_args_list[1].args[0]
        self.assertEqual((installed_args.bundle_id, installed_args.team_id), ('test.lc', 'TEAM'))
        self.assertEqual(installed_args.mode, 'first-install')

    def test_multiple_original_apps_stop_before_signing(self):
        error, backend, sign, _ = self.exercise('upgrade', [
            {'bundle_id': 'test.one', 'team_id': 'ONE'}, {'bundle_id': 'test.two', 'team_id': 'TWO'}])
        self.assertIn('Multiple', str(error))
        self.assertEqual(backend.call_count, 1)
        sign.assert_not_called()

    def test_first_install_with_existing_lc_stops_before_signing(self):
        error, backend, sign, _ = self.exercise('first-install', [{'bundle_id': 'test.lc', 'team_id': 'TEAM'}])
        self.assertIn('already exists', str(error))
        self.assertEqual(backend.call_count, 1)
        sign.assert_not_called()

    def test_sidestore_install_inspects_sidestore_instead_of_lc(self):
        error, backend, sign, _ = self.exercise('first-install', [], 'com.SideStore.SideStore')
        self.assertIsNone(error)
        self.assertEqual(backend.call_args_list[0].args[0].app_family, 'sidestore')
        self.assertTrue(sign.call_args.args[0][6].endswith('SideStore.app'))

    def test_sidestore_upgrade_reads_its_original_identity(self):
        error, backend, _, _ = self.exercise('upgrade', [
            {'bundle_id': 'com.SideStore.SideStore.TEAM', 'team_id': 'TEAM'}], 'com.SideStore.SideStore')
        self.assertIsNone(error)
        self.assertEqual(backend.call_args_list[0].args[0].app_family, 'sidestore')
        self.assertEqual(backend.call_args_list[1].args[0].bundle_id, 'com.SideStore.SideStore.TEAM')

    def test_sidekite_first_install_inspects_sidekite(self):
        error, backend, sign, _ = self.exercise('first-install', [], 'com.zhosix.sidekite',
                                               {'app_family': 'sidekite'})
        self.assertIsNone(error)
        self.assertEqual(backend.call_args_list[0].args[0].app_family, 'sidekite')
        self.assertTrue(sign.call_args.args[0][6].endswith('SideKite.app'))

    def test_sidekite_upgrade_replaces_stale_lc_identity(self):
        error, backend, _, _ = self.exercise('upgrade', [
            {'bundle_id': 'com.zhosix.sidekite.TEAM', 'team_id': 'TEAM'}], 'com.zhosix.sidekite',
            {'app_family': 'livecontainer', 'bundle_id': 'com.kdt.livecontainer.OLD', 'team_id': 'OLD'})
        self.assertIsNone(error)
        self.assertEqual(backend.call_args_list[0].args[0].app_family, 'sidekite')
        self.assertIsNone(backend.call_args_list[0].args[0].bundle_id)
        self.assertIsNone(backend.call_args_list[0].args[0].team_id)
        self.assertEqual(backend.call_args_list[1].args[0].bundle_id, 'com.zhosix.sidekite.TEAM')

    def test_actual_ipa_family_clears_another_apps_stale_identity(self):
        error, backend, _, _ = self.exercise('upgrade', [
            {'bundle_id': 'com.SideStore.SideStore.TEAM', 'team_id': 'TEAM'}], 'com.SideStore.SideStore',
            {'app_family': 'livecontainer', 'bundle_id': 'com.kdt.livecontainer.OLD', 'team_id': 'OLD'})
        self.assertIsNone(error)
        self.assertIsNone(backend.call_args_list[0].args[0].bundle_id)
        self.assertEqual(backend.call_args_list[1].args[0].bundle_id, 'com.SideStore.SideStore.TEAM')
