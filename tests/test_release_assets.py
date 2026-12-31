import contextlib
import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
import os
import stat
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from validate_release import PLATFORMS, validate
from archive_bundle import zip_bundle


class ReleaseAssetsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        for platform in PLATFORMS:
            name = f'LCWireless-{platform}.zip'
            data = f'integrated desktop package for {platform}'.encode()
            (self.directory / name).write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
            (self.directory / f'SHA256SUMS-{platform}.txt').write_text(f'{digest}  {name}\n')

    def check_release(self):
        with contextlib.redirect_stdout(io.StringIO()):
            validate(self.directory)

    def test_accepts_four_complete_clients_and_manifests(self):
        self.check_release()

    def test_rejects_standalone_signer_attachment(self):
        (self.directory / 'isidecli-linux-x86_64').write_bytes(b'signer')
        with self.assertRaisesRegex(ValueError, 'Unexpected release files'):
            self.check_release()

    def test_rejects_manifest_requiring_removed_signer(self):
        with (self.directory / 'SHA256SUMS-linux-x86_64.txt').open('a') as manifest:
            manifest.write('0' * 64 + '  isidecli-linux-x86_64\n')
        with self.assertRaisesRegex(ValueError, 'unexpected or duplicate file'):
            self.check_release()

    def test_rejects_corrupted_client(self):
        (self.directory / 'LCWireless-windows-x86_64.zip').write_bytes(b'corrupted')
        with self.assertRaisesRegex(ValueError, 'Checksum mismatch'):
            self.check_release()

    def test_rejects_previous_tar_download_format(self):
        (self.directory / 'LCWireless-linux-x86_64.tar.gz').write_bytes(b'old format')
        with self.assertRaisesRegex(ValueError, 'Unexpected release files'):
            self.check_release()


class ZipBundleTests(unittest.TestCase):
    def test_preserves_executables_empty_directories_and_framework_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bundle = root / 'LCWireless.app'
            contents = bundle / 'Contents'
            contents.mkdir(parents=True)
            (contents / 'empty').mkdir()
            binary = contents / 'LCWireless'
            binary.write_bytes(b'executable payload')
            binary.chmod(0o755)
            if os.name != 'nt':
                (contents / 'Current').symlink_to('LCWireless')
            archive = root / 'client.zip'
            zip_bundle(bundle, archive)
            with zipfile.ZipFile(archive) as output:
                self.assertIsNone(output.testzip())
                self.assertEqual(output.read('LCWireless.app/Contents/LCWireless'), b'executable payload')
                self.assertIn('LCWireless.app/Contents/empty/', output.namelist())
                if os.name != 'nt':
                    mode = output.getinfo('LCWireless.app/Contents/LCWireless').external_attr >> 16
                    self.assertEqual(stat.S_IMODE(mode), 0o755)
                    link_mode = output.getinfo('LCWireless.app/Contents/Current').external_attr >> 16
                    self.assertTrue(stat.S_ISLNK(link_mode))
                    self.assertEqual(output.read('LCWireless.app/Contents/Current'), b'LCWireless')


if __name__ == '__main__':
    unittest.main()
