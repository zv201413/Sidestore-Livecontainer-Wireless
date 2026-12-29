import asyncio
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from wifi_connection import open_rsd


class TunnelCleanupTests(unittest.IsolatedAsyncioTestCase):
    async def test_failed_open_restores_provider_and_closes_tunnel(self):
        try:
            import pymobiledevice3.remote.userspace_tunnel as userspace
        except ModuleNotFoundError:
            self.skipTest('pymobiledevice3 is installed by the GitHub build')
        original = userspace._create_no_root_tunnel_provider
        closed = []

        class FailingTunnel:
            def __init__(self, **kwargs):
                pass

            async def aopen(self):
                raise ConnectionError('Offline test failure')

            async def aclose(self):
                closed.append(True)

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'Remote.plist'
            path.write_bytes(plistlib.dumps({'UDID': 'TESTDEVICE', 'identifier': 'test',
                                            'private_key': b'x', 'public_key': b'y'}))
            with patch.object(userspace, 'UserspaceRsdTunnel', FailingTunnel):
                with self.assertRaises(ConnectionError):
                    async with open_rsd(path, '127.0.0.1', 1):
                        self.fail('Unexpected tunnel opened')
            self.assertIs(userspace._create_no_root_tunnel_provider, original)
            self.assertEqual(closed, [True])
