import argparse
import asyncio
import datetime as dt
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import wireless
from wifi_connection import load_record


class PreflightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.cert, cls.key = cls.root / 'cert.pem', cls.root / 'key.pem'
        subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                        '-subj', '/CN=Offline test fixture', '-keyout', str(cls.key), '-out', str(cls.cert)],
                       check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def make_app(self, **overrides):
        app = self.root / 'Fixture.app'
        app.mkdir(exist_ok=True)
        (app / 'Info.plist').write_bytes(plistlib.dumps({'CFBundleIdentifier': 'test.lc', 'CFBundleShortVersionString': '1.2.3'}))
        profile = {'TeamIdentifier': ['TESTTEAM'], 'ProvisionedDevices': ['TESTDEVICE'],
                   'ExpirationDate': dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(days=1),
                   'Entitlements': {'application-identifier': 'TESTTEAM.test.lc'}}
        profile.update(overrides)
        source = self.root / 'profile.xml'
        source.write_bytes(plistlib.dumps(profile))
        subprocess.run(['openssl', 'cms', '-sign', '-binary', '-nodetach', '-outform', 'DER',
                        '-in', str(source), '-signer', str(self.cert), '-inkey', str(self.key),
                        '-out', str(app / 'embedded.mobileprovision')], check=True, capture_output=True)
        return app

    def test_valid_cms_profile_and_identity(self):
        info = wireless.validate_app(self.make_app(), 'test.lc', 'TESTTEAM', 'TESTDEVICE')
        self.assertEqual(info['CFBundleShortVersionString'], '1.2.3')

    def test_wrong_bundle_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Bundle ID'):
            wireless.validate_app(self.make_app(), 'different.lc', 'TESTTEAM', 'TESTDEVICE')

    def test_wrong_team_rejected(self):
        with self.assertRaisesRegex(ValueError, 'different Team'):
            wireless.validate_app(self.make_app(), 'test.lc', 'OTHERTEAM', 'TESTDEVICE')

    def test_wrong_device_rejected(self):
        with self.assertRaisesRegex(ValueError, 'paired device'):
            wireless.validate_app(self.make_app(), 'test.lc', 'TESTTEAM', 'OTHERDEVICE')

    def test_expired_profile_rejected(self):
        expired = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) - dt.timedelta(days=1)
        with self.assertRaisesRegex(ValueError, 'expired'):
            wireless.validate_app(self.make_app(ExpirationDate=expired), 'test.lc', 'TESTTEAM', 'TESTDEVICE')

    def test_profile_identifier_rejected(self):
        app = self.make_app(Entitlements={'application-identifier': 'TESTTEAM.different.lc'})
        with self.assertRaisesRegex(ValueError, 'application-identifier'):
            wireless.validate_app(app, 'test.lc', 'TESTTEAM', 'TESTDEVICE')

    def test_lockdown_record_rejected(self):
        path = self.root / 'Lockdown.plist'
        path.write_bytes(plistlib.dumps({'HostID': 'test'}))
        with self.assertRaisesRegex(ValueError, 'Remote Pairing'):
            load_record(path)

    def test_check_only_does_not_open_device(self):
        record = self.root / 'Remote.plist'
        record.write_bytes(plistlib.dumps({'UDID': 'TESTDEVICE', 'identifier': 'test', 'private_key': b'x', 'public_key': b'y'}))
        args = argparse.Namespace(command='install', pairing_file=record, app=self.make_app(),
                                  bundle_id='test.lc', team_id='TESTTEAM', check_only=True)
        with patch('wireless.open_rsd', side_effect=AssertionError('Unexpected device access')):
            result = asyncio.run(wireless.run(args))
        self.assertFalse(result['device_connection_attempted'])

    def test_private_receipt_permissions(self):
        path = self.root / 'receipt.json'
        wireless.private_write(path, b'{}')
        if os.name != 'nt':
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)


if __name__ == '__main__':
    unittest.main()
