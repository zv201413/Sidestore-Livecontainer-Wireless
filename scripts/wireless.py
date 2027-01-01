#!/usr/bin/env python3
"""Inspect, back up configuration, and install a signed .app over Remote Pairing."""
import argparse
import asyncio
import datetime as dt
import hashlib
import json
import logging
import os
import plistlib
import sys
from pathlib import Path, PurePosixPath
from wifi_connection import load_record, open_rsd


def private_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    if hasattr(os, 'fchmod'):
        os.fchmod(fd, 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(data)


def validate_app(path, bundle_id, team_id, udid):
    path = Path(path)
    if not path.is_dir() or path.suffix != '.app':
        raise ValueError('--app must be an extracted, signed .app directory')
    info = plistlib.loads((path / 'Info.plist').read_bytes())
    if info.get('CFBundleIdentifier') != bundle_id:
        raise ValueError('Signed Bundle ID differs from --bundle-id; stop before installing')
    from asn1crypto import cms
    envelope = cms.ContentInfo.load((path / 'embedded.mobileprovision').read_bytes())
    if envelope['content_type'].native != 'signed_data':
        raise ValueError('Provisioning profile is not a CMS signed-data envelope')
    profile = plistlib.loads(envelope['content']['encap_content_info']['content'].native)
    if team_id not in profile.get('TeamIdentifier', []):
        raise ValueError('Provisioning profile belongs to a different Team')
    if udid not in profile.get('ProvisionedDevices', []):
        raise ValueError('Provisioning profile does not cover the paired device')
    expires = profile['ExpirationDate'].replace(tzinfo=dt.timezone.utc)
    if expires <= dt.datetime.now(dt.timezone.utc):
        raise ValueError('Provisioning profile has expired')
    app_id = profile.get('Entitlements', {}).get('application-identifier', '')
    if app_id != f'{team_id}.{bundle_id}':
        raise ValueError('Profile application-identifier differs from the expected Team and Bundle ID')
    return info


def signed_identity(path):
    """Read the signer's output for first installs where there is no old app identity."""
    from asn1crypto import cms
    path = Path(path)
    info = plistlib.loads((path / 'Info.plist').read_bytes())
    envelope = cms.ContentInfo.load((path / 'embedded.mobileprovision').read_bytes())
    if envelope['content_type'].native != 'signed_data':
        raise ValueError('Provisioning profile is not a CMS signed-data envelope')
    profile = plistlib.loads(envelope['content']['encap_content_info']['content'].native)
    teams = profile.get('TeamIdentifier', [])
    if len(teams) != 1 or not teams[0] or not info.get('CFBundleIdentifier'):
        raise ValueError('Cannot read an unambiguous signed Bundle ID and Team')
    return info['CFBundleIdentifier'], teams[0]


async def backup_config(rsd, bundle_id, dest):
    from pymobiledevice3.services.house_arrest import HouseArrestService
    dest = Path(dest)
    if dest.exists():
        raise ValueError('Backup directory already exists; choose a new --backup-dir')
    dest.mkdir(parents=True, mode=0o700)
    manifest = {'bundle_id': bundle_id, 'files': [], 'root_entries': {}, 'skipped': [],
                'scope': 'Small configuration files only; excludes Keychain, App Groups and guest apps'}
    async with await HouseArrestService.create(rsd, bundle_id) as afc:
        for root in ('/Documents', '/Library/Preferences', '/Library/Application Support'):
            try:
                manifest['root_entries'][root] = await afc.listdir(root)
            except Exception as exc:
                manifest['skipped'].append({'path': root, 'reason': type(exc).__name__})
                continue
            queue = [(root, 0)]
            visited = 0
            while queue and visited < 500:
                directory, depth = queue.pop(0)
                for name in await afc.listdir(directory):
                    if name in ('.', '..'):
                        continue
                    visited += 1
                    remote = str(PurePosixPath(directory) / name)
                    try:
                        st = await afc.stat(remote)
                        if st.get('st_ifmt') == 'S_IFDIR':
                            if depth < 2 and name.lower() not in ('apps', 'applications', 'containers', 'caches', 'inbox'):
                                queue.append((remote, depth + 1))
                            continue
                        if not name.lower().endswith(('.plist', '.json', '.sqlite', '.sqlite3', '.db', '.mobiledevicepairing')):
                            continue
                        if int(st.get('st_size', 0)) > 5 * 1024 * 1024:
                            manifest['skipped'].append({'path': remote, 'reason': 'over 5 MiB'})
                            continue
                        data = await afc.get_file_contents(remote)
                        private_write(dest / remote.lstrip('/'), data)
                        manifest['files'].append({'path': remote, 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
                    except Exception as exc:
                        manifest['skipped'].append({'path': remote, 'reason': type(exc).__name__})
            if queue:
                manifest['skipped'].append({'path': root, 'reason': '500 entry traversal limit'})
    private_write(dest / 'manifest.json', json.dumps(manifest, indent=2).encode())
    if not manifest['files']:
        raise ValueError('No configuration files backed up; inspect device access before upgrading')
    return manifest


async def verify_backup(rsd, bundle_id, manifest):
    from pymobiledevice3.services.house_arrest import HouseArrestService
    present = unchanged = 0
    async with await HouseArrestService.create(rsd, bundle_id) as afc:
        for entry in manifest['files']:
            try:
                data = await afc.get_file_contents(entry['path'])
                present += 1
                unchanged += hashlib.sha256(data).hexdigest() == entry['sha256']
            except Exception:
                pass
        entries = await afc.listdir('/Documents')
    return {'config_files_present': present, 'config_files_unchanged': unchanged,
            'backed_up_config_files': len(manifest['files']),
            'original_documents_entries_present': set(manifest['root_entries'].get('/Documents', [])).issubset(entries)}


async def run(args):
    record = load_record(args.pairing_file)
    if args.command == 'install':
        if getattr(args, 'mode', 'upgrade') not in ('upgrade', 'first-install'):
            raise ValueError('Unknown installation mode')
        info = validate_app(args.app, args.bundle_id, args.team_id, record['UDID'])
        if args.check_only:
            return {'local_preflight_passed': True, 'signed_version': info['CFBundleShortVersionString'],
                    'device_connection_attempted': False}
    from pymobiledevice3.services.installation_proxy import InstallationProxyService
    async with open_rsd(args.pairing_file, args.device_ip, args.port) as rsd:
        if args.command == 'backup-config':
            manifest = await backup_config(rsd, args.bundle_id, args.backup_dir)
            return {'configuration_files_saved': len(manifest['files']), 'skipped': len(manifest['skipped'])}
        async with InstallationProxyService(rsd) as proxy:
            apps = await proxy.get_apps(bundle_identifiers=[args.bundle_id] if args.bundle_id else None)
            if args.command == 'inspect':
                family = getattr(args, 'app_family', 'livecontainer')
                return {'apps': [{'bundle_id': k, 'version': v.get('CFBundleShortVersionString'),
                                  'team_id': v.get('Entitlements', {}).get('com.apple.developer.team-identifier')}
                                 for k, v in apps.items()
                                 if args.bundle_id or (family in k.lower() if family in ('livecontainer', 'sidestore', 'sidekite')
                                                      else k == family or k.startswith(family + '.'))]}
            old = apps.get(args.bundle_id)
            mode = getattr(args, 'mode', 'upgrade')
            if args.command == 'install' and mode == 'first-install':
                if old:
                    raise ValueError('The app already exists; select upgrade mode to preserve its data')
            elif not old:
                raise ValueError('Existing app not found under --bundle-id; select first-install only for a new app')
            old = old or {}
            old_team = old.get('Entitlements', {}).get('com.apple.developer.team-identifier')
            if args.team_id and old_team and old_team != args.team_id:
                raise ValueError('Existing installed app belongs to a different Team')
            if args.command == 'verify':
                manifest = json.loads((Path(args.backup_dir) / 'manifest.json').read_text())
                if manifest['bundle_id'] != args.bundle_id:
                    raise ValueError('Backup manifest belongs to a different Bundle ID')
                return {'installed_version': old.get('CFBundleShortVersionString'),
                        **await verify_backup(rsd, args.bundle_id, manifest)}
            manifest = None
            if mode == 'upgrade':
                manifest = await backup_config(rsd, args.bundle_id, args.backup_dir)

            def progress(percent, *unused):
                print(json.dumps({'install_progress': percent}), flush=True)

            await proxy.install_from_local(Path(args.app).resolve(),
                                           cmd='Upgrade' if mode == 'upgrade' else 'Install',
                                           handler=progress, developer=True)
            new = (await proxy.get_apps(bundle_identifiers=[args.bundle_id])).get(args.bundle_id, {})
            if new.get('CFBundleShortVersionString') != info['CFBundleShortVersionString']:
                raise ValueError('Installation returned but device version does not match the signed app')
            result = {'installed': True, 'installation_mode': mode,
                      'bundle_id': args.bundle_id, 'team_id': args.team_id,
                      'old_version': old.get('CFBundleShortVersionString'),
                      'new_version': new.get('CFBundleShortVersionString')}
            if manifest is not None:
                result.update(data_container_path_unchanged=old.get('Container') == new.get('Container'),
                              **await verify_backup(rsd, args.bundle_id, manifest))
            return result


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    for command in ('inspect', 'backup-config', 'install', 'verify'):
        s = sub.add_parser(command)
        s.add_argument('--pairing-file', required=True)
        s.add_argument('--device-ip', required=True, help='iPad Wi-Fi address; never copy another device address')
        s.add_argument('--port', type=int, default=0, help='0 discovers the device port; otherwise use its Remote Pairing port')
        s.add_argument('--bundle-id', required=command != 'inspect')
        s.add_argument('--team-id', required=command == 'install')
        s.add_argument('--receipt', help='Optional private JSON receipt path')
        if command != 'inspect':
            s.add_argument('--backup-dir', required=command != 'install')
        if command == 'install':
            s.add_argument('--mode', choices=('upgrade', 'first-install'), default='upgrade')
            s.add_argument('--app', required=True)
            s.add_argument('--check-only', action='store_true', help='Validate local files without connecting or installing')
    return p


def main():
    args = parser().parse_args()
    if args.command == 'install' and args.mode == 'upgrade' and not args.check_only and not args.backup_dir:
        parser().error('install requires --backup-dir unless --check-only is used')
    logging.disable(logging.CRITICAL)
    try:
        result = asyncio.run(run(args))
        if args.receipt:
            private_write(args.receipt, json.dumps(result, indent=2).encode())
        print(json.dumps(result, ensure_ascii=False), flush=True)
        return 0
    except KeyboardInterrupt:
        print('Interrupted; tunnel cleanup requested', file=sys.stderr)
        return 130
    except Exception as exc:
        print(f'{type(exc).__name__}: {exc}', file=sys.stderr)
        print('An install failure can occur after device changes; inspect the installed version before retrying.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
