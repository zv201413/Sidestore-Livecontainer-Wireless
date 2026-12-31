import io
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from ipa_sources import IPA_PRESETS, app_family, ipa_info, prepare_ipa


def ipa_bytes(bundle_id='com.kdt.livecontainer'):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w') as archive:
        archive.writestr('Payload/App.app/Info.plist', plistlib.dumps({'CFBundleIdentifier': bundle_id}))
        archive.writestr('Payload/App.app/PlugIns/SideStore.app/Info.plist',
                         plistlib.dumps({'CFBundleIdentifier': 'com.SideStore.SideStore'}))
    return output.getvalue()


class IpaSourceTests(unittest.TestCase):
    def test_local_ipa_is_used_without_downloading_or_changing_it(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'local.ipa'
            data = ipa_bytes()
            path.write_bytes(data)
            with patch('ipa_sources.urlopen') as request:
                self.assertEqual(prepare_ipa(str(path), Path(temporary) / 'task'), path.resolve())
            request.assert_not_called()
            self.assertEqual(path.read_bytes(), data)
            self.assertEqual(app_family(ipa_info(path)), 'livecontainer')

    def test_all_presets_download_valid_ipa_to_the_task_directory(self):
        for _, url, family in IPA_PRESETS.values():
            with self.subTest(url=url), tempfile.TemporaryDirectory() as temporary:
                data = ipa_bytes('com.SideStore.SideStore' if family == 'sidestore' else 'com.kdt.livecontainer')
                response = io.BytesIO(data)
                response.headers = {'Content-Length': str(len(data))}
                with patch('ipa_sources.urlopen', return_value=response) as request:
                    path = prepare_ipa(url, temporary)
                self.assertEqual(request.call_args.args[0].full_url, url)
                self.assertEqual(path.read_bytes(), data)
                self.assertEqual(app_family(ipa_info(path)), family)
                self.assertFalse(path.with_suffix('.ipa.part').exists())

    def test_download_page_and_truncated_download_are_rejected_and_cleaned_up(self):
        for data, length in [(b'<html>Release page</html>', 0), (ipa_bytes(), 999999)]:
            with self.subTest(length=length), tempfile.TemporaryDirectory() as temporary:
                response = io.BytesIO(data)
                response.headers = {'Content-Length': str(length)}
                with patch('ipa_sources.urlopen', return_value=response), self.assertRaises(ValueError):
                    prepare_ipa('https://example.invalid/file.ipa', temporary)
                self.assertEqual(list(Path(temporary).iterdir()), [])

    def test_interrupted_download_removes_partial_file(self):
        class BrokenResponse(io.BytesIO):
            headers = {}

            def read(self, size):
                raise TimeoutError('connection interrupted')

        with tempfile.TemporaryDirectory() as temporary:
            with patch('ipa_sources.urlopen', return_value=BrokenResponse()), self.assertRaises(TimeoutError):
                prepare_ipa('https://example.invalid/file.ipa', temporary)
            self.assertEqual(list(Path(temporary).iterdir()), [])

    def test_invalid_local_file_stops_before_signing(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'bad.ipa'
            path.write_text('not an IPA')
            with self.assertRaisesRegex(ValueError, '无效'):
                prepare_ipa(str(path), temporary)
