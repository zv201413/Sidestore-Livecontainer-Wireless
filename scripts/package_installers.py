"""Build and verify installers from the existing, verified portable ZIPs."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile


INSTALLERS = {
    'linux-x86_64': 'LCWireless-linux-x86_64.deb',
    'windows-x86_64': 'LCWireless-windows-x86_64-setup.exe',
    'macos-arm64': 'LCWireless-macos-arm64.dmg',
    'macos-x86_64': 'LCWireless-macos-x86_64.dmg',
}


def release_version(tag):
    version = tag.removeprefix('v')
    if not re.fullmatch(r'\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.]+)?', version):
        raise ValueError('Expected a release version such as v1.1.0')
    return version


def checksum(path):
    with Path(path).open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def extract_portable(archive, manifest, destination, platform):
    archive, manifest, destination = map(Path, (archive, manifest, destination))
    expected = f'LCWireless-{platform}.zip'
    entries = manifest.read_text(encoding='utf-8').splitlines()
    if len(entries) != 1 or entries[0].split('  ', 1) != [checksum(archive), expected] or archive.name != expected:
        raise ValueError('Portable ZIP does not match its original SHA256 manifest')
    destination.mkdir(parents=True, exist_ok=True)
    if sys.platform == 'win32':
        with zipfile.ZipFile(archive) as zipped:
            zipped.extractall(destination)
    else:
        # Native unzip preserves the executable bits and macOS framework links.
        subprocess.run(['unzip', '-q', str(archive.resolve()), '-d', str(destination.resolve())], check=True)
    bundle = destination / ('LCWireless.app' if platform.startswith('macos-') else 'LCWireless')
    if not bundle.is_dir():
        raise ValueError('Portable ZIP is missing the integrated application directory')
    return bundle


def build_deb(bundle, version, output, work):
    payload = work / 'deb'
    app = payload / 'opt/lc-wireless'
    app.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(bundle, app, symlinks=True)
    executable = app / 'LCWireless'
    executable.chmod(executable.stat().st_mode | 0o111)
    (payload / 'usr/bin').mkdir(parents=True)
    (payload / 'usr/bin/lcwireless').symlink_to('/opt/lc-wireless/LCWireless')
    applications = payload / 'usr/share/applications'
    applications.mkdir(parents=True)
    (applications / 'lc-wireless.desktop').write_text(
        '[Desktop Entry]\nType=Application\nName=LC Wireless\n'
        'Name[zh_CN]=LC Wireless 无线安装助手\n'
        'Comment=Sign and install iOS apps over Wi-Fi\n'
        'Exec=/opt/lc-wireless/LCWireless\nIcon=lc-wireless\n'
        'Terminal=false\nCategories=Utility;\nStartupNotify=true\n', encoding='utf-8')
    icons = payload / 'usr/share/icons/hicolor/scalable/apps'
    icons.mkdir(parents=True)
    (icons / 'lc-wireless.svg').write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect width="64" height="64" rx="14" fill="#2563eb"/>'
        '<path d="M15 17v30h15v-6h-9V17zm25 0a10 10 0 0 0-10 10v10a10 10 0 0 0 10 10h9v-6h-9a4 4 0 0 1-4-4V27a4 4 0 0 1 4-4h9v-6z" fill="white"/>'
        '</svg>\n', encoding='utf-8')
    control = payload / 'DEBIAN'
    control.mkdir()
    installed_size = sum(p.stat().st_size for p in app.rglob('*') if p.is_file() and not p.is_symlink()) // 1024
    (control / 'control').write_text(
        'Package: lc-wireless\n'
        f'Version: {version.replace("-", "~")}\n'
        'Section: utils\nPriority: optional\nArchitecture: amd64\n'
        'Maintainer: LC Wireless <zv201413@users.noreply.github.com>\n'
        f'Installed-Size: {installed_size}\n'
        'Depends: libc6 (>= 2.39), libgcc-s1, libstdc++6, libx11-6, libxext6, libxrender1, libxss1, libxcb1, libxi6, libxfixes3, libdbus-1-3, zlib1g\n'
        'Homepage: https://github.com/zv201413/Sidestore-Livecontainer-Wireless\n'
        'Description: LC Wireless desktop signing and Wi-Fi installation assistant\n'
        ' Includes the desktop application, worker and native signing tool.\n', encoding='utf-8')
    subprocess.run(['dpkg-deb', '--build', '--root-owner-group', '-Zgzip', str(payload), str(output)], check=True)


def build_windows(bundle, version, output, work):
    compiler = shutil.which('ISCC') or shutil.which('iscc')
    if not compiler:
        compiler = str(Path(os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)')) / 'Inno Setup 6/ISCC.exe')
    source = str(bundle.resolve()).replace('"', '""')
    script = work / 'LCWireless.iss'
    script.write_text(rf'''[Setup]
AppId={{{{278169D6-3291-47F3-91C7-4D3A19D4F023}}
AppName=LC Wireless
AppVersion={version}
AppPublisher=LC Wireless
AppPublisherURL=https://github.com/zv201413/Sidestore-Livecontainer-Wireless
DefaultDirName={{localappdata}}\Programs\LCWireless
DefaultGroupName=LC Wireless
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
OutputDir={output.parent.resolve()}
OutputBaseFilename={output.stem}
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={{app}}\LCWireless.exe
CloseApplications=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts:"

[Files]
Source: "{source}\*"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{{autoprograms}}\LC Wireless"; Filename: "{{app}}\LCWireless.exe"; WorkingDir: "{{app}}"
Name: "{{autodesktop}}\LC Wireless"; Filename: "{{app}}\LCWireless.exe"; WorkingDir: "{{app}}"; Tasks: desktopicon

[Run]
Filename: "{{app}}\LCWireless.exe"; Description: "Launch LC Wireless"; Flags: nowait postinstall skipifsilent
''', encoding='utf-8-sig')
    subprocess.run([compiler, '/Qp', str(script)], check=True)


def build_dmg(bundle, version, output, work):
    payload = work / 'dmg'
    payload.mkdir()
    shutil.copytree(bundle, payload / 'LCWireless.app', symlinks=True)
    (payload / 'Applications').symlink_to('/Applications')
    subprocess.run(['hdiutil', 'create', '-volname', f'LC Wireless {version}', '-srcfolder', str(payload),
                    '-format', 'UDZO', '-ov', str(output)], check=True)
    subprocess.run(['hdiutil', 'verify', str(output)], check=True)


def build_installer(bundle, platform, version, directory, work):
    directory, work = Path(directory), Path(work)
    directory.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    output = directory / INSTALLERS[platform]
    if platform == 'linux-x86_64':
        build_deb(Path(bundle), version, output, work)
    elif platform == 'windows-x86_64':
        build_windows(Path(bundle), version, output, work)
    else:
        build_dmg(Path(bundle), version, output, work)
    if not output.is_file() or not output.stat().st_size:
        raise ValueError('Installer builder did not produce a package')
    (directory / f'SHA256SUMS-installers-{platform}.txt').write_text(
        f'{checksum(output)}  {output.name}\n', encoding='utf-8')
    return output


def smoke_install(installer, platform, work):
    """Install, launch from the installed location, and clean up on a disposable runner."""
    env = dict(os.environ, LC_WIRELESS_SMOKE='1')
    if platform == 'linux-x86_64':
        subprocess.run(['sudo', 'apt-get', 'install', '-y', str(installer.resolve())], check=True)
        try:
            subprocess.run(['desktop-file-validate', '/usr/share/applications/lc-wireless.desktop'], check=True)
            subprocess.run(['xvfb-run', '-a', 'lcwireless'], env=env, check=True, timeout=60)
        finally:
            subprocess.run(['sudo', 'apt-get', 'remove', '-y', 'lc-wireless'], check=True)
        if Path('/opt/lc-wireless').exists():
            raise ValueError('Linux uninstall left the application directory behind')
    elif platform == 'windows-x86_64':
        command = [str(installer.resolve()), '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/SP-']
        subprocess.run(command, check=True, timeout=180)
        installed = Path(os.environ['LOCALAPPDATA']) / 'Programs/LCWireless'
        try:
            shortcut = Path(os.environ['APPDATA']) / 'Microsoft/Windows/Start Menu/Programs/LC Wireless.lnk'
            if not shortcut.is_file():
                raise ValueError('Windows installer did not create the Start Menu shortcut')
            subprocess.run([str(installed / 'LCWireless.exe')], env=env, check=True, timeout=60)
        finally:
            subprocess.run([str(installed / 'unins000.exe'), '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART'],
                           check=True, timeout=180)
        if (installed / 'LCWireless.exe').exists():
            raise ValueError('Windows uninstall left the application executable behind')
    else:
        mount = (work / 'mounted').resolve()
        mount.mkdir()
        installed = (work / 'installed/LCWireless.app').resolve()
        installed.parent.mkdir(parents=True)
        subprocess.run(['hdiutil', 'attach', '-nobrowse', '-readonly', '-mountpoint', str(mount), str(installer)], check=True)
        try:
            if not (mount / 'Applications').is_symlink():
                raise ValueError('DMG is missing the Applications installation shortcut')
            subprocess.run(['ditto', str(mount / 'LCWireless.app'), str(installed)], check=True)
        finally:
            subprocess.run(['hdiutil', 'detach', str(mount)], check=True)
        subprocess.run([str(installed / 'Contents/MacOS/LCWireless')], env=env, check=True, timeout=60)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--platform', required=True, choices=INSTALLERS)
    parser.add_argument('--release-tag', required=True)
    parser.add_argument('--source-dir', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, default=Path('downloads/installers'))
    parser.add_argument('--work-dir', type=Path, default=Path('build/installers'))
    parser.add_argument('--smoke-install', action='store_true')
    args = parser.parse_args()
    version = release_version(args.release_tag)
    archive = args.source_dir / f'LCWireless-{args.platform}.zip'
    manifest = args.source_dir / f'SHA256SUMS-{args.platform}.txt'
    bundle = extract_portable(archive, manifest, args.work_dir / 'source', args.platform)
    installer = build_installer(bundle, args.platform, version, args.output_dir, args.work_dir / 'package')
    if args.smoke_install:
        smoke_install(installer, args.platform, args.work_dir)
    print('Verified installer:', installer, flush=True)


if __name__ == '__main__':
    main()
