import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from anisette_settings import default_anisette_server


class AnisetteSettingsTests(unittest.TestCase):
    def test_saved_assistant_server_takes_priority_over_iloader(self):
        with tempfile.TemporaryDirectory() as temp:
            preferences = Path(temp) / 'preferences.json'
            preferences.write_text(json.dumps({'anisetteServer3-1': 'http://127.0.0.1:12336'}))
            self.assertEqual(default_anisette_server({'anisette_server': 'https://chosen.example.invalid'}, preferences),
                             'https://chosen.example.invalid')

    def test_existing_iloader_custom_server_is_used_on_first_launch(self):
        with tempfile.TemporaryDirectory() as temp:
            preferences = Path(temp) / 'preferences.json'
            preferences.write_text(json.dumps({'anisetteServer3-1': 'http://127.0.0.1:12336/'}))
            self.assertEqual(default_anisette_server({}, preferences), 'http://127.0.0.1:12336')

    def test_unavailable_or_invalid_iloader_preferences_use_default(self):
        with tempfile.TemporaryDirectory() as temp:
            preferences = Path(temp) / 'preferences.json'
            self.assertEqual(default_anisette_server({}, preferences), 'ani.iloader.app')
            for text in ('invalid json', '[]', '{"anisetteServer3-1":null}', '{"anisetteServer3-1":"file:///private"}'):
                preferences.write_text(text)
                self.assertEqual(default_anisette_server({}, preferences), 'ani.iloader.app')
