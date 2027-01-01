import sys
from pathlib import Path
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from saved_credentials import CredentialStore


class SavedCredentialTests(unittest.TestCase):
    def test_saved_credentials_use_a_case_insensitive_account_in_the_app_namespace(self):
        backend = Mock()
        backend.get_password.return_value = 'saved-password'
        store = CredentialStore(backend)
        store.set('User@Example.com', 'saved-password')
        self.assertEqual(store.get('USER@example.com'), 'saved-password')
        backend.set_password.assert_called_once_with('LCWireless', 'user@example.com', 'saved-password')
        backend.get_password.assert_called_once_with('LCWireless', 'user@example.com')

    def test_delete_removes_the_saved_secret_and_accepts_an_account_without_a_secret(self):
        backend = Mock()
        store = CredentialStore(backend)
        backend.get_password.return_value = 'saved-password'
        store.delete('User@Example.com')
        backend.delete_password.assert_called_once_with('LCWireless', 'user@example.com')
        backend.reset_mock()
        backend.get_password.return_value = None
        store.delete('User@Example.com')
        backend.delete_password.assert_not_called()

    def test_unavailable_system_store_reports_failure_to_the_caller(self):
        backend = Mock()
        backend.set_password.side_effect = RuntimeError('locked credential store')
        with self.assertRaisesRegex(RuntimeError, 'locked'):
            CredentialStore(backend).set('user@example.com', 'saved-password')
