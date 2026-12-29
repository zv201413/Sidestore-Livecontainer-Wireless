"""Open the same root-free Remote Pairing tunnel used in the successful install."""
import asyncio
import ipaddress
import plistlib
from contextlib import asynccontextmanager
from pathlib import Path


def load_record(path):
    path = Path(path)
    if path.stat().st_size > 1024 * 1024:
        raise ValueError('Pairing file is too large; select your device pairing plist')
    try:
        record = plistlib.loads(path.read_bytes())
    except (ValueError, plistlib.InvalidFileException) as exc:
        raise ValueError('Invalid pairing plist; export your device pairing file again') from exc
    required = ('UDID', 'identifier', 'private_key', 'public_key')
    if not isinstance(record, dict) or any(not record.get(k) for k in required):
        raise ValueError('Use your own SideStore Remote Pairing plist; Lockdown pairing is a different format')
    return record


def matching_ports(answers, device_ip):
    """Use only Bonjour answers for the IP the user selected."""
    target = ipaddress.ip_address(device_ip.split('%')[0])
    ports = []
    for answer in answers:
        if not 1 <= answer.port <= 65535:
            continue
        for address in answer.addresses:
            try:
                matches = ipaddress.ip_address(address.full_ip.split('%')[0]) == target
            except ValueError:
                continue
            if matches and answer.port not in ports:
                ports.append(answer.port)
    return ports


async def remote_ports(device_ip, port):
    ipaddress.ip_address(device_ip.split('%')[0])
    if port:
        if not 1 <= port <= 65535:
            raise ValueError('Remote Pairing port must be between 1 and 65535, or 0 for automatic')
        return [port]
    from pymobiledevice3.bonjour import browse_remotepairing
    try:
        answers = await asyncio.wait_for(browse_remotepairing(timeout=3), 5)
        ports = matching_ports(answers, device_ip)
    except (OSError, asyncio.TimeoutError):
        ports = []
    # Keep discovery bounded and retain the usual port when multicast is unavailable.
    return list(dict.fromkeys(ports[:2] + [49152]))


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
        ports = await remote_ports(device_ip, port)
        failures = []
        for candidate in ports:
            provider = ExistingRecordService(record['UDID'], device_ip, candidate)
            provider.identifier = record['identifier']
            try:
                await asyncio.wait_for(provider.connect(autopair=False), 15)
                return provider, None
            except asyncio.CancelledError:
                await provider.close()
                raise
            except Exception as exc:
                await provider.close()
                failures.append(f'{candidate}: {type(exc).__name__}')
        raise ConnectionError('Remote Pairing connection failed (' + ', '.join(failures) +
                              '); check the device IP, unlock it, and verify its pairing file and Developer Mode')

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
        if rsd.udid != record['UDID']:
            raise ValueError('Connected device differs from the pairing file; stop before installing')
        yield rsd
    finally:
        userspace._create_no_root_tunnel_provider = original
        tunnel_service.SSLPSKContext = original_psk_context
        await asyncio.wait_for(tunnel.aclose(), 15)
