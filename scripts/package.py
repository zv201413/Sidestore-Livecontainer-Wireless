"""Run on GitHub runners: package native GUI, worker and Rust signer."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from archive_bundle import zip_bundle
import hashlib
import importlib.metadata
import json

p = argparse.ArgumentParser()
p.add_argument('--platform', required=True)
a = p.parse_args()
root = Path(__file__).resolve().parents[1]
os.chdir(root)
exe = '.exe' if sys.platform == 'win32' else ''
signer = root / 'vendor/isideload/target/release' / ('isidecli' + exe)
inputs = root / 'build/inputs'
inputs.mkdir(parents=True, exist_ok=True)
shutil.copy2(signer, inputs / ('isidecli' + exe))

# pytun_pmd3 must be collected explicitly: on Windows it loads its bundled
# wintun/bin/amd64/wintun.dll by path at import time, so PyInstaller's
# dependency analysis does not see that DLL and the frozen worker fails
# with PyInstallerImportError when the tunnel modules are first imported.
collect = ['--collect-all', 'pymobiledevice3', '--collect-all', 'pytun_pmd3',
           '--collect-all', 'pmd_pytcp', '--collect-all', 'pmd_net_addr',
           '--collect-all', 'asn1crypto']
common = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean', '--paths', 'scripts']
subprocess.run(common + ['--onefile', '--console', '--name', 'LCWirelessWorker',
               '--distpath', 'build/worker-dist', '--workpath', 'build/worker-build',
               '--add-binary', f'{inputs / ("isidecli" + exe)}{os.pathsep}bin'] + collect + ['scripts/worker.py'], check=True)
worker = root / 'build/worker-dist' / ('LCWirelessWorker' + exe)
subprocess.run([str(worker), '--self-test'], check=True)
icons = root / 'assets/icons'
gui_options = ['--add-data', f'{icons / "lc-wireless-48.png"}{os.pathsep}assets/icons',
               '--add-data', f'{icons / "lc-wireless-256.png"}{os.pathsep}assets/icons']
if sys.platform in ('win32', 'darwin'):
    gui_options += ['--icon', str(icons / ('lc-wireless.ico' if sys.platform == 'win32' else 'lc-wireless.icns'))]
subprocess.run(common + ['--onedir', '--windowed', '--name', 'LCWireless',
               '--workpath', 'build/gui-build', '--add-binary', f'{worker}{os.pathsep}bin']
               + gui_options + collect + ['--collect-all', 'keyring', 'scripts/desktop.py'], check=True)

bundle = root / 'dist' / ('LCWireless.app' if sys.platform == 'darwin' else 'LCWireless')
documentation = bundle / 'Contents/Resources' if sys.platform == 'darwin' else bundle
for name in ('LICENSE', 'COPYING', 'THIRD_PARTY.md'):
    shutil.copy2(root / name, documentation / name)
licenses = []
for distribution in importlib.metadata.distributions():
    texts = []
    for file in distribution.files or []:
        name = str(file).lower()
        if ('license' in name or 'copying' in name) and distribution.locate_file(file).is_file():
            try:
                content = distribution.locate_file(file).read_text(encoding='utf-8')
            except (UnicodeError, OSError):
                continue
            texts.append({'file': str(file), 'text': content})
    licenses.append({'name': distribution.metadata.get('Name'), 'version': distribution.version,
                     'license': distribution.metadata.get('License-Expression') or distribution.metadata.get('License'),
                     'license_files': texts})
(documentation / 'DEPENDENCY-LICENSES.json').write_text(json.dumps(licenses, ensure_ascii=False, indent=2), encoding='utf-8')
gui = bundle / 'Contents/MacOS/LCWireless' if sys.platform == 'darwin' else bundle / ('LCWireless' + exe)
env = dict(os.environ, LC_WIRELESS_SMOKE='1')
command = [str(gui)]
if sys.platform.startswith('linux'):
    command = ['xvfb-run', '-a'] + command
subprocess.run(command, env=env, check=True, timeout=60)

downloads = root / 'downloads'
downloads.mkdir(exist_ok=True)
archive = downloads / f'LCWireless-{a.platform}.zip'
zip_bundle(bundle, archive)
binary = downloads / f'isidecli-{a.platform}{exe}'
shutil.copy2(signer, binary)
lines = []
with archive.open('rb') as file:
    lines.append(f'{hashlib.file_digest(file, "sha256").hexdigest()}  {archive.name}\n')
(downloads / f'SHA256SUMS-{a.platform}.txt').write_text(''.join(lines))
print('Packaged', archive.name, flush=True)
