"""Open the same root-free Remote Pairing tunnel used in the successful install."""
import asyncio
import plistlib
from contextlib import asynccontextmanager
from pathlib import Path


def load_record(path):
    record = plistlib.loads(Path(path).read_bytes())
    required = ('UDID', 'identifier', 'private_key', 'public_key')
    if not isinstance(record, dict) or any(not record.get(k) for k in required):
        raise ValueError('Use your own SideStore Remote Pairing plist; Lockdown pairing is a different format')
    return record


@asynccontextmanager
async def open_rsd(pairing_path, device_ip, port):
    from pymobiledevice3.remote.tunnel_service import RemotePairingTunnelService
    import pymobiledevice3.remote.userspace_tunnel as userspace
    import pymobiledevice3.remote.tunnel_service as tunnel_service

    record = load_record(pairing_path)

    class ExistingRecordService(RemotePairingTunnelService):
        @property
        def pair_record(self):
            return {'private_key': record['private_key'], 'public_key': record['public_key'],
                    'host_identifier': record['identifier'],
                    'remote_unlock_host_key': record.get('remote_unlock_host_key', '')}

    async def provider_factory(*args, **kwargs):
        provider = ExistingRecordService(record['UDID'], device_ip, port)
        provider.identifier = record['identifier']
        try:
            await asyncio.wait_for(provider.connect(autopair=False), 15)
        except BaseException:
            await provider.close()
            raise
        return provider, None

    original = userspace._create_no_root_tunnel_provider
    original_psk_context = tunnel_service.SSLPSKContext
    if original_psk_context is not None:
        def configured_psk_context(protocol):
            context = original_psk_context(protocol)
            context.set_ciphers('PSK-AES256-GCM-SHA384:PSK-AES128-GCM-SHA256')
            return context
        tunnel_service.SSLPSKContext = configured_psk_context
    tunnel = userspace.UserspaceRsdTunnel(autopair=False)
    userspace._create_no_root_tunnel_provider = provider_factory
    try:
        rsd = await asyncio.wait_for(tunnel.aopen(), 60)
        userspace._create_no_root_tunnel_provider = original
        yield rsd
    finally:
        userspace._create_no_root_tunnel_provider = original
        tunnel_service.SSLPSKContext = original_psk_context
        await asyncio.wait_for(tunnel.aclose(), 15)
