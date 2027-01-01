import datetime as dt
import os
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from wifi_connection import export_record_xml, import_record_xml, load_record, record_xml


class PairingXMLTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'Remote.mobiledevicepairing'
        self.record = {'UDID': 'TESTDEVICE', 'identifier': 'test-host',
                       'private_key': b'\x00\xffprivate', 'public_key': b'public',
                       'remote_unlock_host_key': b'unlock',
                       'extra': {'date': dt.datetime(2026, 12, 31),
                                 'values': [True, 42, '设备 <test> & host']}}
        self.source.write_bytes(plistlib.dumps(self.record, fmt=plistlib.FMT_BINARY))

    def test_binary_export_preserves_all_fields_and_source(self):
        before = self.source.read_bytes()
        destination = export_record_xml(self.source, self.root / 'Remote.xml')
        self.assertTrue(destination.read_bytes().startswith(b'<?xml'))
        self.assertEqual(load_record(destination), self.record)
        self.assertEqual(self.source.read_bytes(), before)
        if os.name != 'nt':
            self.assertEqual(destination.stat().st_mode & 0o777, 0o600)

    def test_xml_input_and_clipboard_text_round_trip(self):
        self.source.write_bytes(plistlib.dumps(self.record, fmt=plistlib.FMT_XML))
        self.assertEqual(plistlib.loads(record_xml(self.source).decode('utf-8').encode()), self.record)

    def test_pasted_xml_is_saved_privately_and_loads_without_data_loss(self):
        text = '\ufeff  ' + plistlib.dumps(self.record).decode('utf-8') + '\n'
        destination = import_record_xml(text, self.root / 'pairing')
        self.assertEqual(load_record(destination), self.record)
        self.assertEqual(destination.parent, self.root / 'pairing')
        if os.name != 'nt':
            self.assertEqual(destination.stat().st_mode & 0o777, 0o600)

    def test_each_paste_creates_a_new_record(self):
        text = plistlib.dumps(self.record).decode('utf-8')
        first = import_record_xml(text, self.root)
        second = import_record_xml(text, self.root)
        self.assertNotEqual(first, second)
        self.assertEqual(load_record(first), load_record(second))

    def test_invalid_paste_does_not_create_files_or_directories(self):
        directory = self.root / 'pairing'
        for text in ('', ' \n', '<plist><dict>', plistlib.dumps({'HostID': 'test'}).decode(), 'x' * (1024 * 1024 + 1)):
            with self.subTest(text=text[:20]):
                with self.assertRaises(ValueError):
                    import_record_xml(text, directory)
                self.assertFalse(directory.exists())

    def test_paste_must_fit_the_size_limit_when_reopened(self):
        text = plistlib.dumps(self.record).decode()
        compact = text[text.index('<plist'):]
        with patch('wifi_connection.MAX_RECORD_BYTES', len(compact.encode())), \
                self.assertRaisesRegex(ValueError, '格式化后的 XML'):
            import_record_xml(compact, self.root / 'pairing')
        self.assertFalse((self.root / 'pairing').exists())

    def test_failed_paste_save_cleans_up_partial_record(self):
        text = plistlib.dumps(self.record).decode('utf-8')
        original = tempfile.NamedTemporaryFile

        def failing_output(**kwargs):
            output = original(**kwargs)
            def fail_write(_):
                raise OSError('disk full')
            output.write = fail_write
            return output

        with patch('wifi_connection.tempfile.NamedTemporaryFile', side_effect=failing_output):
            with self.assertRaises(OSError):
                import_record_xml(text, self.root)
        self.assertFalse(list(self.root.glob('RemotePairing-*.xml')))

    def test_refuses_to_overwrite_source_or_alias(self):
        before = self.source.read_bytes()
        with self.assertRaisesRegex(ValueError, '不同的保存路径'):
            export_record_xml(self.source, self.source)
        alias = self.root / 'alias.xml'
        os.link(self.source, alias)
        with self.assertRaisesRegex(ValueError, '不同的保存路径'):
            export_record_xml(self.source, alias)
        if os.name != 'nt':
            link = self.root / 'link.xml'
            link.symlink_to(self.source)
            with self.assertRaisesRegex(ValueError, '不同的保存路径'):
                export_record_xml(self.source, link)
        self.assertEqual(self.source.read_bytes(), before)

    def test_rejects_lockdown_and_malformed_xml_without_writing(self):
        destination = self.root / 'Remote.xml'
        for data in (plistlib.dumps({'HostID': 'test'}), b'<?xml version="1.0"?><plist><dict>',
                     b'<?xml version="1.0"?><plist><date>invalid</date></plist>',
                     b'<?xml version="1.0"?><plist><key>orphan</key></plist>',
                     b'<?xml version="1.0" encoding="unknown"?><plist/>'):
            self.source.write_bytes(data)
            with self.assertRaises(ValueError):
                export_record_xml(self.source, destination)
            self.assertFalse(destination.exists())

    def test_failed_save_preserves_destination_and_removes_temporary_file(self):
        destination = self.root / 'Remote.xml'
        destination.write_bytes(b'previous file')
        with patch('wifi_connection.os.replace', side_effect=OSError('disk error')):
            with self.assertRaises(OSError):
                export_record_xml(self.source, destination)
        self.assertEqual(destination.read_bytes(), b'previous file')
        self.assertFalse(list(self.root.glob('.pairing-*')))

    def test_replacing_existing_copy_keeps_private_permissions(self):
        destination = self.root / 'Remote.xml'
        destination.write_bytes(b'old')
        destination.chmod(0o644)
        export_record_xml(self.source, destination)
        self.assertEqual(load_record(destination), self.record)
        if os.name != 'nt':
            self.assertEqual(destination.stat().st_mode & 0o777, 0o600)


if __name__ == '__main__':
    unittest.main()
