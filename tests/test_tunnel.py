import asyncio
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from wifi_connection import matching_ports, open_rsd, remote_ports


class PortDiscoveryTests(unittest.IsolatedAsyncioTestCase):
    async def test_discovery_never_uses_another_devices_ports(self):
        def answer(port, *ips):
            return SimpleNamespace(port=port, addresses=[SimpleNamespace(full_ip=ip) for ip in ips])
        answers = [answer(50001, '192.0.2.2'), answer(50002, '192.0.2.1'),
                   answer(50002, '192.0.2.1'), answer(65536, '192.0.2.1')]
        self.assertEqual(matching_ports(answers, '192.0.2.1'), [50002])
        with patch('pymobiledevice3.bonjour.browse_remotepairing', AsyncMock(return_value=answers)):
            self.assertEqual(await remote_ports('192.0.2.1', 0), [50002, 49152])

    async def test_explicit_port_does_not_browse_or_switch_ports(self):
        with patch('pymobiledevice3.bonjour.browse_remotepairing', AsyncMock()) as browse:
            self.assertEqual(await remote_ports('192.0.2.1', 50002), [50002])
            browse.assert_not_awaited()

    async def test_multicast_failure_preserves_usual_port(self):
        with patch('pymobiledevice3.bonjour.browse_remotepairing', AsyncMock(side_effect=OSError)):
            self.assertEqual(await remote_ports('192.0.2.1', 0), [49152])

    async def test_invalid_port_is_rejected_before_discovery(self):
        for port in (-1, 65536):
            with self.assertRaisesRegex(ValueError, 'port'):
                await remote_ports('192.0.2.1', port)


class TunnelCleanupTests(unittest.IsolatedAsyncioTestCase):
    async def test_retry_closes_failed_provider_and_checks_device_identity(self):
        import pymobiledevice3.remote.userspace_tunnel as userspace
        import pymobiledevice3.remote.tunnel_service as tunnel_service
        original = userspace._create_no_root_tunnel_provider
        original_psk = tunnel_service.SSLPSKContext
        connections, closed = [], []

        async def connect(provider, **kwargs):
            connections.append(provider.port)
            if provider.port == 50001:
                raise ConnectionError('stale port')

        async def close(provider):
            closed.append(provider.port)

        class Tunnel:
            def __init__(self, **kwargs):
                self.provider = None

            async def aopen(self):
                self.provider, _ = await userspace._create_no_root_tunnel_provider()
                return SimpleNamespace(udid='OTHERDEVICE')

            async def aclose(self):
                if self.provider:
                    await self.provider.close()

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'Remote.plist'
            path.write_bytes(plistlib.dumps({'UDID': 'TESTDEVICE', 'identifier': 'test',
                                            'private_key': b'x', 'public_key': b'y'}))
            with patch.object(userspace, 'UserspaceRsdTunnel', Tunnel), \
                    patch.object(tunnel_service.RemotePairingTunnelService, 'connect', connect), \
                    patch.object(tunnel_service.RemotePairingTunnelService, 'close', close), \
                    patch('wifi_connection.remote_ports', AsyncMock(return_value=[50001, 50002])):
                with self.assertRaisesRegex(ValueError, 'differs'):
                    async with open_rsd(path, '192.0.2.1', 0):
                        self.fail('Wrong device accepted')
        self.assertEqual(connections, [50001, 50002])
        self.assertEqual(closed, [50001, 50002])
        self.assertIs(userspace._create_no_root_tunnel_provider, original)
        self.assertIs(tunnel_service.SSLPSKContext, original_psk)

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
