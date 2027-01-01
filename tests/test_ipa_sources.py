import io
import json
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from ipa_sources import (IPA_PRESETS, SIDEKITE_LATEST, SIDEKITE_RELEASE_API,
                         app_family, ipa_info, prepare_ipa, source_family)


def ipa_bytes(bundle_id='com.kdt.livecontainer'):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w') as archive:
        archive.writestr('Payload/App.app/Info.plist', plistlib.dumps({'CFBundleIdentifier': bundle_id}))
        archive.writestr('Payload/App.app/PlugIns/SideStore.app/Info.plist',
                         plistlib.dumps({'CFBundleIdentifier': 'com.SideStore.SideStore'}))
    return output.getvalue()


def http_response(data):
    response = io.BytesIO(data)
    response.headers = {'Content-Length': str(len(data))}
    return response


def release_bytes(version='v99.0', name='SideKite_99.0.ipa'):
    url = f'https://github.com/zhosix/sidekite/releases/download/{version}/{name}'
    return json.dumps({'tag_name': version, 'assets': [
        {'name': 'release-notes.txt', 'browser_download_url': 'https://example.invalid/notes'},
        {'name': name, 'browser_download_url': url},
    ]}).encode(), url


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
                data = ipa_bytes({'sidestore': 'com.SideStore.SideStore',
                                  'livecontainer': 'com.kdt.livecontainer',
                                  'sidekite': 'com.zhosix.sidekite'}[family])
                responses = [http_response(data)]
                download_url = url
                if family == 'sidekite':
                    release, download_url = release_bytes()
                    responses.insert(0, http_response(release))
                with patch('ipa_sources.urlopen', side_effect=responses) as request:
                    path = prepare_ipa(url, temporary)
                self.assertEqual(request.call_args.args[0].full_url, download_url)
                self.assertEqual(path.read_bytes(), data)
                self.assertEqual(app_family(ipa_info(path)), family)
                self.assertFalse(path.with_suffix('.ipa.part').exists())

    def test_sidekite_queries_latest_each_install_and_follows_changing_asset_names(self):
        data = ipa_bytes('com.zhosix.sidekite')
        with tempfile.TemporaryDirectory() as temporary:
            responses, urls = [], []
            versions = [('v99.0', 'SideKite_99.0.ipa'), ('v100.0', 'SideKite-iOS.IPA')]
            for version, name in versions:
                release, url = release_bytes(version, name)
                responses.extend([http_response(release), http_response(data)])
                urls.append(url)
            stages = []
            with patch('ipa_sources.urlopen', side_effect=responses) as request:
                for index, (version, name) in enumerate(versions):
                    path = prepare_ipa(SIDEKITE_LATEST, Path(temporary) / str(index), stages.append)
                    self.assertEqual(path.read_bytes(), data)
                    self.assertIn(f'已选择 SideKite {version}：{name}', stages)
            self.assertEqual([call.args[0].full_url for call in request.call_args_list],
                             [SIDEKITE_RELEASE_API, urls[0], SIDEKITE_RELEASE_API, urls[1]])

    def test_invalid_latest_release_stops_before_downloading_ipa(self):
        asset = {'name': 'SideKite.ipa', 'browser_download_url': 'https://example.invalid/app.ipa'}
        cases = [b'not json', b'[]', b'{}', json.dumps({'assets': {}}).encode(),
                 json.dumps({'assets': []}).encode(),
                 json.dumps({'assets': [asset, asset]}).encode(),
                 json.dumps({'assets': [{'name': 'SideKite.ipa'}]}).encode(),
                 json.dumps({'assets': [dict(asset, browser_download_url='file:///app.ipa')]}).encode()]
        for release in cases:
            with self.subTest(release=release), tempfile.TemporaryDirectory() as temporary:
                with patch('ipa_sources.urlopen', return_value=http_response(release)) as request:
                    with self.assertRaises(ValueError):
                        prepare_ipa(SIDEKITE_LATEST, Path(temporary) / 'task')
                self.assertEqual(request.call_count, 1)
                self.assertEqual(list(Path(temporary).iterdir()), [])

    def test_failed_latest_lookup_has_retry_message_and_never_uses_old_version(self):
        failures = [HTTPError(SIDEKITE_RELEASE_API, code, 'failed', {}, None)
                    for code in (403, 429, 500)] + [URLError('offline'), TimeoutError('timeout')]
        for failure in failures:
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as temporary:
                with patch('ipa_sources.urlopen', side_effect=failure) as request:
                    with self.assertRaisesRegex(ValueError, '重试.*直链'):
                        prepare_ipa(SIDEKITE_LATEST, Path(temporary) / 'task')
                self.assertEqual(request.call_count, 1)
                self.assertEqual(list(Path(temporary).iterdir()), [])

    def test_sidekite_is_recognized_from_preset_and_imported_ipa(self):
        url = IPA_PRESETS['sidekite-stable'][1]
        self.assertEqual(source_family(url), 'sidekite')
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'SideKite.ipa'
            path.write_bytes(ipa_bytes('com.zhosix.sidekite'))
            self.assertEqual(source_family(str(path)), 'sidekite')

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
