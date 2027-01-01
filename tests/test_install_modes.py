import argparse
from contextlib import asynccontextmanager
from pathlib import Path
import plistlib
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import wireless
from desktop import upgrade_identity


class IdentitySelectionTests(unittest.TestCase):
    def test_reads_the_only_original_app(self):
        self.assertEqual(upgrade_identity([{'bundle_id': 'test.lc', 'team_id': 'TEAM'}]), ('test.lc', 'TEAM'))

    def test_never_guesses_between_two_installed_apps(self):
        apps = [{'bundle_id': 'test.one', 'team_id': 'ONE'}, {'bundle_id': 'test.two', 'team_id': 'TWO'}]
        with self.assertRaisesRegex(ValueError, 'Multiple'):
            upgrade_identity(apps)
        self.assertEqual(upgrade_identity(apps, 'test.two'), ('test.two', 'TWO'))

    def test_user_override_cannot_change_known_original_team(self):
        with self.assertRaisesRegex(ValueError, 'differs'):
            upgrade_identity([{'bundle_id': 'test.lc', 'team_id': 'TEAM'}], team_id='OTHER')

    def test_missing_team_requires_an_explicit_value(self):
        apps = [{'bundle_id': 'test.lc', 'team_id': None}]
        with self.assertRaisesRegex(ValueError, 'Cannot read'):
            upgrade_identity(apps)
        self.assertEqual(upgrade_identity(apps, team_id='TEAM'), ('test.lc', 'TEAM'))


class InstallModeTests(unittest.IsolatedAsyncioTestCase):
    async def test_inspection_filters_the_selected_app_family(self):
        installed = {
            'com.kdt.livecontainer.TEAM': {},
            'com.SideStore.SideStore.TEAM': {},
            'com.zhosix.sidekite.TEAM': {},
            'com.example.other': {},
        }

        class Proxy:
            def __init__(self, rsd):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                pass

            async def get_apps(self, **kwargs):
                return installed

        @asynccontextmanager
        async def connection(*args):
            yield SimpleNamespace(udid='TESTDEVICE')

        for family, expected in [('livecontainer', 'com.kdt.livecontainer.TEAM'),
                                 ('sidestore', 'com.SideStore.SideStore.TEAM'),
                                 ('sidekite', 'com.zhosix.sidekite.TEAM'),
                                 ('com.example.other', 'com.example.other')]:
            with self.subTest(family=family), patch('wireless.load_record', return_value={}), \
                    patch('wireless.open_rsd', connection), \
                    patch('pymobiledevice3.services.installation_proxy.InstallationProxyService', Proxy):
                result = await wireless.run(argparse.Namespace(command='inspect', pairing_file='Remote.plist',
                    device_ip='192.0.2.1', port=0, bundle_id=None, team_id=None, app_family=family))
            self.assertEqual([app['bundle_id'] for app in result['apps']], [expected])

    async def exercise(self, mode, old, installed_version='2.0'):
        from pymobiledevice3.services.installation_proxy import InstallationProxyService
        called = []

        class Proxy:
            def __init__(self, rsd):
                self.installed = False

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                pass

            async def get_apps(self, **kwargs):
                if self.installed:
                    return {'test.lc': {'CFBundleShortVersionString': installed_version}}
                return {'test.lc': old} if old else {}

            async def install_from_local(self, app, **kwargs):
                called.append(kwargs['cmd'])
                self.installed = True

        @asynccontextmanager
        async def connection(*args):
            yield SimpleNamespace(udid='TESTDEVICE')

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'Remote.plist'
            path.write_bytes(plistlib.dumps({'UDID': 'TESTDEVICE', 'identifier': 'test',
                                            'private_key': b'x', 'public_key': b'y'}))
            args = argparse.Namespace(command='install', mode=mode, pairing_file=path,
                                      device_ip='192.0.2.1', port=0, app=Path(temp) / 'LC.app',
                                      bundle_id='test.lc', team_id='TEAM', check_only=False,
                                      backup_dir=Path(temp) / 'backup')
            backup = AsyncMock(return_value={})
            verify = AsyncMock(return_value={'config_files_present': 1})
            with patch('wireless.open_rsd', connection), \
                    patch('wireless.validate_app', return_value={'CFBundleShortVersionString': '2.0'}), \
                    patch('pymobiledevice3.services.installation_proxy.InstallationProxyService', Proxy), \
                    patch('wireless.backup_config', backup), patch('wireless.verify_backup', verify):
                try:
                    result = await wireless.run(args)
                except ValueError as exc:
                    result = exc
        return result, called, backup, verify

    async def test_first_install_uses_install_without_backup(self):
        result, called, backup, verify = await self.exercise('first-install', None)
        self.assertTrue(result['installed'])
        self.assertEqual(result['installation_mode'], 'first-install')
        self.assertIsNone(result['old_version'])
        self.assertNotIn('data_container_path_unchanged', result)
        self.assertEqual(called, ['Install'])
        backup.assert_not_awaited()
        verify.assert_not_awaited()

    async def test_first_install_refuses_to_overwrite_an_existing_app(self):
        result, called, backup, _ = await self.exercise('first-install', {'CFBundleShortVersionString': '1.0'})
        self.assertIsInstance(result, ValueError)
        self.assertIn('already exists', str(result))
        self.assertEqual(called, [])
        backup.assert_not_awaited()

    async def test_upgrade_requires_an_existing_app(self):
        result, called, backup, _ = await self.exercise('upgrade', None)
        self.assertIsInstance(result, ValueError)
        self.assertEqual(called, [])
        backup.assert_not_awaited()

    async def test_upgrade_keeps_backup_and_upgrade_command(self):
        result, called, backup, verify = await self.exercise('upgrade', {'CFBundleShortVersionString': '1.0'})
        self.assertEqual(called, ['Upgrade'])
        self.assertEqual(result['old_version'], '1.0')
        self.assertEqual(result['config_files_present'], 1)
        backup.assert_awaited_once()
        verify.assert_awaited_once()

    async def test_upgrade_rejects_different_installed_team(self):
        result, called, backup, _ = await self.exercise(
            'upgrade', {'Entitlements': {'com.apple.developer.team-identifier': 'OTHER'}})
        self.assertIsInstance(result, ValueError)
        self.assertEqual(called, [])
        backup.assert_not_awaited()

    async def test_install_is_not_success_until_device_version_matches(self):
        result, called, _, _ = await self.exercise('first-install', None, installed_version='wrong')
        self.assertIsInstance(result, ValueError)
        self.assertIn('version', str(result))
        self.assertEqual(called, ['Install'])
