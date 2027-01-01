"""Open the source GUI without contacting Apple or an iPad."""
from pathlib import Path
import json
import io
import plistlib
import sys
import tempfile
from types import SimpleNamespace
import tkinter as tk
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from desktop import App
from ipa_sources import IPA_PRESETS

class MemoryCredentials:
    def __init__(self):
        self.passwords = {}

    def get(self, email):
        return self.passwords.get(email.casefold())

    def set(self, email, password):
        self.passwords[email.casefold()] = password

    def delete(self, email):
        self.passwords.pop(email.casefold(), None)

root = tk.Tk()
temporary = tempfile.TemporaryDirectory()
settings = Path(temporary.name) / 'settings.json'
settings.write_text(json.dumps({'anisette_server': 'ani.iloader.app'}))
credentials = MemoryCredentials()
app = App(root, settings_path=settings, credential_store=credentials)
root.update()
assert app.ipa_buttons['sidekite-stable'].cget('text') == 'SideKite\n最新版'
assert root.winfo_width() >= 750
assert app.install_button.cget('text') == '签名并无线安装'
assert app.install_button.cget('style') == 'Install.TButton'
assert app.style.lookup('Install.TButton', 'foreground') == '#ffffff'
assert app.action_font.cget('weight') == 'bold'
assert app.values['anisette_server'].get() == 'ani.iloader.app'
assert app.values['port'].get() == '0'
assert not app.advanced.winfo_manager()
app.toggle_advanced()
root.update()
assert app.advanced.winfo_manager() == 'pack'
app.values['bundle_id'].set('previous-app')
app.values['team_id'].set('previous-team')
app.values['mode'].set('first-install')
app.mode_changed()
assert not app.values['bundle_id'].get()
assert not app.values['team_id'].get()
app.toggle_advanced()
root.update()
assert not app.advanced.winfo_manager()
app.night_button.invoke()
root.update()
assert app.night_mode.get()
assert app.log.cget('background') == '#1b1d21'
assert app.style.lookup('TEntry', 'fieldbackground') == '#1b1d21'
assert json.loads(settings.read_text())['night_mode'] is True
assert app.connection_light.cget('background') == '#24262b'
assert app.style.lookup('Install.TButton', 'background') == '#2584ff'
app.install_button.configure(state='disabled')
assert app.style.lookup('Install.TButton', 'background', ('disabled',)) == '#30333a'
app.install_button.configure(state='normal')
root.geometry('900x850')
root.update()
assert app.log.winfo_height() > 0
assert app.log.winfo_rooty() + app.log.winfo_height() < root.winfo_rooty() + root.winfo_height()
for button in app.ipa_buttons.values():
    assert button.winfo_width() >= button.winfo_reqwidth()
    assert button.winfo_rootx() + button.winfo_width() <= root.winfo_rootx() + root.winfo_width()
    assert button.winfo_height() <= 2 * app.ipa_font.metrics('linespace') + 20

if sys.platform.startswith('linux'):
    # Aqua popup menus can block until user input; exercise native dismissal on Linux.
    app.ui.open_device_pairing_menu()
    root.update()
    assert app.pairing_menu.winfo_ismapped()
    app.pairing_menu.event_generate('<Escape>')
    root.update()
    assert not app.pairing_menu.winfo_ismapped()
    assert root.grab_current() is not app.pairing_menu
    app.ui.open_pairing_menu()
    root.update()
    app.ui.open_pairing_menu()
    root.update()
    assert not app.pairing_menu.winfo_ismapped()
    app.ui.open_device_pairing_menu()
    root.update()
    app.pairing_menu.event_generate('<ButtonPress-1>', x=-20, y=-20)
    app.pairing_menu.event_generate('<ButtonRelease-1>', x=-20, y=-20)
    root.update()
    assert not app.pairing_menu.winfo_ismapped()
    assert root.grab_current() is not app.pairing_menu

for key, (_, url, family) in IPA_PRESETS.items():
    app.values['bundle_id'].set('old-app')
    app.values['team_id'].set('old-team')
    previous_family = app.selected_family
    app.ipa_buttons[key].invoke()
    assert app.values['ipa'].get() == url
    assert app.ipa_source.get() == key
    assert app.selected_family == family
    assert app.ipa_buttons[key].instate(['selected'])
    assert all(button.instate(['!selected']) for name, button in app.ipa_buttons.items() if name != key)
    if family != previous_family:
        assert not app.values['bundle_id'].get()
        assert not app.values['team_id'].get()
    target = {'sidestore': 'SideStore', 'livecontainer': 'SideStore+LC', 'sidekite': 'SideKite'}[family]
    assert app.mode_buttons[0].cget('text') == '覆盖更新已有 ' + target
    assert not app.source_details.winfo_manager()
assert '解析' in app.ui.source_hint.get()
app.source_toggle_button.invoke()
assert app.source_details.winfo_manager() == 'pack'
app.source_toggle_button.invoke()
assert not app.source_details.winfo_manager()

with patch('tkinter.filedialog.askopenfilename', return_value=''):
    app.ipa_buttons['custom'].invoke()
assert app.ipa_source.get() == 'sidekite-stable'
with patch('tkinter.filedialog.askopenfilename', return_value='/tmp/imported.ipa'):
    app.ipa_buttons['custom'].invoke()
assert app.values['ipa'].get() == '/tmp/imported.ipa'
assert app.ipa_source.get() == 'custom'
assert app.source_details.winfo_manager() == 'pack'
app.values['ipa'].set('https://example.invalid/custom.ipa')
assert app.ipa_source.get() == 'custom'
root.update()
assert app.log.winfo_height() >= app.log.winfo_reqheight()
root.geometry('1800x1000')
root.update()
assert app.ui.workspace.winfo_width() == root.winfo_width() - 32
assert abs(app.ui.workspace.winfo_rootx() - root.winfo_rootx() - 16) <= 1
assert app.ui.entries['email'].winfo_width() <= 260
assert app.ui.device_entry.winfo_width() <= 260
assert app.ui.pairing_entry.winfo_width() <= 460
assert app.ipa_entry.winfo_width() <= 500
root.geometry('1000x850')
root.update()

record = {'UDID': 'TESTDEVICE', 'identifier': 'test-host', 'private_key': b'private', 'public_key': b'public'}
source = Path(temporary.name) / 'Remote.mobiledevicepairing'
source.write_bytes(plistlib.dumps(record, fmt=plistlib.FMT_BINARY))
app.values['pairing_file'].set(str(source))
app.pairing_menu.invoke('复制 XML')
assert plistlib.loads(root.clipboard_get().encode('utf-8')) == record
assert 'private' not in app.log.get('1.0', 'end')
destination = Path(temporary.name) / 'Remote.xml'
with patch('tkinter.filedialog.asksaveasfilename', return_value=str(destination)):
    app.pairing_menu.invoke('导出 XML…')
assert plistlib.loads(destination.read_bytes()) == record
assert source.read_bytes().startswith(b'bplist')
assert app.values['pairing_file'].get() == str(destination)

app.values['work_dir'].set(str(Path(temporary.name) / 'work'))
app.pairing_menu.invoke('粘贴 XML…')
root.update()
assert app.pairing_dialog.winfo_exists()
assert app.pairing_editor.cget('background') == '#1b1d21'
assert plistlib.loads(app.pairing_editor.get('1.0', 'end-1c').encode()) == record
app.pairing_save_button.invoke()
imported = Path(app.values['pairing_file'].get())
assert imported.parent == Path(temporary.name) / 'work' / 'pairing'
assert plistlib.loads(imported.read_bytes()) == record
assert not app.pairing_dialog.winfo_exists()
assert 'private' not in app.log.get('1.0', 'end')

app.pairing_menu.invoke('粘贴 XML…')
app.pairing_editor.delete('1.0', 'end')
app.pairing_editor.insert('1.0', '<plist><dict>')
app.pairing_save_button.invoke()
assert app.pairing_dialog.winfo_exists()
assert app.pairing_error.get()
assert app.values['pairing_file'].get() == str(imported)
app.root.clipboard_clear()
app.root.clipboard_append(plistlib.dumps(record).decode())
app.pairing_clipboard_button.invoke()
assert not app.pairing_error.get()
app.night_button.invoke()
assert app.pairing_editor.cget('background') == '#f7f8fb'
app.night_button.invoke()
assert app.pairing_editor.cget('background') == '#1b1d21'
app.pairing_dialog.destroy()
assert list(imported.parent.glob('*.xml')) == [imported]

app.values['device_ip'].set('192.0.2.1')
app.connection_target = app.current_connection_target()
app.messages.put(('line', json.dumps({'event': 'inspection', 'apps': []})))
app.poll()
assert app.connection_status.get() == '连接正常'
assert app.connection_light.itemcget(app.connection_dot, 'fill') == '#22c55e'
app.night_button.invoke()
assert app.log.cget('background') == '#f7f8fb'
assert app.style.lookup('Install.TButton', 'background') == '#2563eb'
assert app.connection_light.itemcget(app.connection_dot, 'fill') == '#22c55e'
app.messages.put(('exit', 1))
app.poll()
assert app.connection_light.itemcget(app.connection_dot, 'fill') == '#ef4444'
app.set_connection(True)
app.values['device_ip'].set('192.0.2.2')
assert app.connection_status.get() == '待检查'
app.messages.put(('line', json.dumps({'event': 'inspection', 'apps': []})))
app.poll()
assert app.connection_status.get() == '信息已更改'
assert app.connection_light.itemcget(app.connection_dot, 'fill') == '#ef4444'

app.night_button.invoke()
app.values['email'].set('user@example.com')
app.values['password'].set('saved-secret-for-offline-test')
assert not app.ui.show_password.get()
assert app.ui.entries['password'].cget('show') == '•'
app.ui.show_password_button.invoke()
assert app.ui.show_password.get()
assert app.ui.entries['password'].cget('show') == ''
assert app.values['password'].get() == 'saved-secret-for-offline-test'
app.ui.show_password_button.invoke()
assert app.ui.entries['password'].cget('show') == '•'
app.ui.save_account_button.invoke()
assert app.saved_apple_ids == ['user@example.com']
assert credentials.get('USER@example.com') == 'saved-secret-for-offline-test'
assert 'saved-secret-for-offline-test' not in settings.read_text()
app.values['password'].set('replacement-secret')
with patch.object(app, 'save_settings', side_effect=OSError('disk full')), patch('tkinter.messagebox.showerror'):
    app.ui.save_account_button.invoke()
assert credentials.get('user@example.com') == 'saved-secret-for-offline-test'
app.values['email'].set('unavailable@example.com')
with patch.object(credentials, 'set', side_effect=RuntimeError('store unavailable')), patch('tkinter.messagebox.showerror'):
    app.ui.save_account_button.invoke()
assert app.saved_apple_ids == ['user@example.com']
assert 'unavailable@example.com' not in settings.read_text()
app.night_button.invoke()
app.night_button.invoke()
assert json.loads(settings.read_text())['saved_apple_ids'] == ['user@example.com']
app.values['email'].set('another@example.com')
app.values['password'].set('stale-password')
app.use_account()
assert app.values['email'].get() == 'user@example.com'
assert app.values['password'].get() == 'saved-secret-for-offline-test'
assert app.process is None
assert 'saved-secret-for-offline-test' not in app.log.get('1.0', 'end')

# Connection checks preserve the password and do not send credentials to the worker.
process = SimpleNamespace(stdin=io.StringIO(), stdout=[], poll=lambda: None, wait=lambda: 0)
with patch('desktop.subprocess.Popen', return_value=process), patch('desktop.threading.Thread'):
    app.start('inspect')
assert app.values['password'].get() == 'saved-secret-for-offline-test'
inspection_config = json.loads(process.stdin.getvalue())
assert 'password' not in inspection_config and 'email' not in inspection_config
app.process = None
app.ui.set_busy(False)

# Missing-password errors identify the field even when a preset IPA is selected.
app.select_ipa('sidekite-stable')
app.values['password'].set('')
with patch('tkinter.messagebox.showerror') as error, patch('desktop.subprocess.Popen') as spawn:
    app.start('install')
assert error.call_args.args[1] == '请填写或选择：账户密码。'
spawn.assert_not_called()
app.use_account()

# Login accepts typed credentials without any selected saved account, IPA or device.
app.ui.account_list.selection_clear(0, 'end')
app.values['email'].set('typed@example.invalid')
app.values['password'].set('typed-test-secret')
app.values['pairing_file'].set('')
app.values['device_ip'].set('')
app.values['ipa'].set('')
app.ui.account_buttons()
assert app.ui.use_account_button.cget('state') == 'normal'
app.set_connection(True)
process = SimpleNamespace(stdin=io.StringIO(), stdout=[], poll=lambda: None, wait=lambda: 0)
with patch('desktop.subprocess.Popen', return_value=process), patch('desktop.threading.Thread'):
    app.ui.use_account_button.invoke()
assert json.loads(process.stdin.getvalue())['action'] == 'login'
assert app.login_status.get() == '登录中…'
assert app.connection_status.get() == '连接正常'
app.process = None
app.messages.put(('line', json.dumps({'event': 'auth_challenge', 'text': '输入验证码'})))
app.poll()
assert app.login_status.get() == '需要验证码'
app.messages.put(('line', json.dumps({'event': 'authentication', 'success': True})))
app.messages.put(('exit', 0))
app.poll()
assert app.login_status.get() == '登录成功'
app.values['password'].set('changed-test-secret')
assert app.login_status.get() == '未登录'
app.messages.put(('line', json.dumps({'event': 'authentication', 'success': False})))
app.messages.put(('exit', 1))
app.poll()
assert app.login_status.get() == '登录失败'
assert app.connection_status.get() == '连接正常'
app.login_status.set('登录中…')
app.messages.put(('exit', 0))
app.poll()
assert app.login_status.get() == '登录失败'
app.active_action = None
app.ui.refresh_accounts('user@example.com')
app.use_account()

with patch.object(app, 'task_running', return_value=True):
    app.ui.set_busy(True)
    assert app.ui.use_account_button.cget('state') == 'disabled'
    assert app.ui.entries['password'].instate(['disabled'])
    assert app.ui.otp_entry.instate(['!disabled'])
app.ui.set_busy(False)
assert app.ui.use_account_button.cget('state') == 'normal'
assert app.cancel_button.cget('state') == 'disabled'
second_root = tk.Toplevel(root)
restored = App(second_root, settings_path=settings, credential_store=credentials)
assert restored.night_mode.get()
assert restored.log.cget('background') == '#1b1d21'
assert restored.saved_apple_ids == ['user@example.com']
assert restored.values['email'].get() == 'user@example.com'
assert restored.values['anisette_server'].get() == 'ani.iloader.app'
assert not restored.values['password'].get()
restored.use_account()
assert restored.values['password'].get() == 'saved-secret-for-offline-test'
restored.ui.delete_account_button.invoke()
assert restored.saved_apple_ids == []
assert credentials.get('user@example.com') is None
assert not restored.values['email'].get()
assert not restored.values['password'].get()
second_root.destroy()
root.destroy()
temporary.cleanup()
print('Desktop GUI, IPA presets/import/input, night mode, pairing XML and connection indicator passed; no device or account connection attempted')
