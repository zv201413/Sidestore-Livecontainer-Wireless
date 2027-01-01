import contextlib
import hashlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from archive_bundle import zip_bundle
from package_installers import INSTALLERS, build_installer, checksum, extract_portable, release_version
from validate_installers import validate


class InstallerAssetsTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        for platform, name in INSTALLERS.items():
            data = ('installer for ' + platform).encode()
            (self.directory / name).write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
            (self.directory / f'SHA256SUMS-installers-{platform}.txt').write_text(f'{digest}  {name}\n')

    def check(self):
        with contextlib.redirect_stdout(io.StringIO()):
            validate(self.directory)

    def test_accepts_complete_installer_set(self):
        self.check()

    def test_rejects_corrupted_installer(self):
        (self.directory / INSTALLERS['windows-x86_64']).write_bytes(b'corrupted')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            self.check()

    def test_rejects_manifest_with_an_unrelated_file(self):
        manifest = self.directory / 'SHA256SUMS-installers-linux-x86_64.txt'
        manifest.write_text('0' * 64 + '  LCWireless-linux-x86_64.zip\n')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            self.check()

    def test_rejects_extra_portable_asset_in_the_installer_upload(self):
        (self.directory / 'LCWireless-linux-x86_64.zip').write_bytes(b'portable')
        with self.assertRaisesRegex(ValueError, 'Unexpected'):
            self.check()


class InstallerBuildTests(unittest.TestCase):
    def test_release_versions(self):
        self.assertEqual(release_version('v1.1.0'), '1.1.0')
        with self.assertRaises(ValueError):
            release_version('../version')

    def test_verified_portable_zip_is_extracted_without_modifying_it(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            bundle = root / 'LCWireless'
            bundle.mkdir()
            executable = bundle / 'LCWireless'
            executable.write_bytes(b'application')
            executable.chmod(0o755)
            archive = root / 'LCWireless-linux-x86_64.zip'
            zip_bundle(bundle, archive)
            digest = checksum(archive)
            manifest = root / 'SHA256SUMS-linux-x86_64.txt'
            manifest.write_text(f'{digest}  {archive.name}\n')
            extracted = extract_portable(archive, manifest, root / 'extracted', 'linux-x86_64')
            self.assertEqual((extracted / 'LCWireless').read_bytes(), b'application')
            self.assertEqual(checksum(archive), digest)
            if sys.platform != 'win32':
                self.assertTrue(os.access(extracted / 'LCWireless', os.X_OK))
            manifest.write_text('0' * 64 + f'  {archive.name}\n')
            with patch('package_installers.subprocess.run') as command:
                with self.assertRaisesRegex(ValueError, 'SHA256'):
                    extract_portable(archive, manifest, root / 'bad', 'linux-x86_64')
            command.assert_not_called()

    @unittest.skipUnless(shutil.which('dpkg-deb') and sys.platform.startswith('linux'), 'Linux package tool required')
    def test_deb_contains_executable_menu_entry_and_bundled_dependencies(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            bundle = root / 'LCWireless'
            (bundle / '_internal/bin').mkdir(parents=True)
            (bundle / 'LCWireless').write_bytes(b'application')
            (bundle / '_internal/bin/LCWirelessWorker').write_bytes(b'worker')
            installer = build_installer(bundle, 'linux-x86_64', '1.1.0', root / 'out', root / 'work')
            fields = subprocess.check_output(['dpkg-deb', '-f', str(installer)], text=True)
            self.assertIn('Package: lc-wireless', fields)
            self.assertIn('Version: 1.1.0', fields)
            self.assertIn('Architecture: amd64', fields)
            self.assertIn('libc6 (>= 2.39)', fields)
            subprocess.run(['dpkg-deb', '-x', str(installer), str(root / 'installed')], check=True)
            installed = root / 'installed'
            self.assertTrue(os.access(installed / 'opt/lc-wireless/LCWireless', os.X_OK))
            self.assertEqual((installed / 'opt/lc-wireless/_internal/bin/LCWirelessWorker').read_bytes(), b'worker')
            self.assertTrue((installed / 'usr/bin/lcwireless').is_symlink())
            desktop = (installed / 'usr/share/applications/lc-wireless.desktop').read_text()
            self.assertIn('Exec=/opt/lc-wireless/LCWireless', desktop)
            self.assertIn('Icon=lc-wireless', desktop)
            self.assertTrue((installed / 'usr/share/icons/hicolor/scalable/apps/lc-wireless.svg').is_file())
            self.assertFalse((bundle / 'LCWireless').stat().st_mode & 0o111)


if __name__ == '__main__':
    unittest.main()
