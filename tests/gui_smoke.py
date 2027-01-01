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
settings.write_text(json.dumps({'anisette_server': 'ani.iloader.app'}), encoding='utf-8')
credentials = MemoryCredentials()
app = App(root, settings_path=settings, credential_store=credentials)
app.values['work_dir'].set(str(Path(temporary.name) / 'work'))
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
assert json.loads(settings.read_text(encoding='utf-8'))['night_mode'] is True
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
assert json.loads(settings.read_text(encoding='utf-8'))['last_pairing_file'] == str(imported)
assert app.pairing_display.get() == imported.name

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
for key in ('email', 'password'):
    field = app.ui.entries[key]
    app.values[key].set('sample input')
    field.focus_force()
    root.update()
    field.selection_clear()
    field.icursor(3)
    field.event_generate('<Control-a>')
    assert field.selection_present(), key
    assert field.index('sel.first') == 0 and field.index('sel.last') == field.index('end')
    field.event_generate('<KeyPress-x>')
    assert field.get() == 'x', key

app.values['email'].set('user@example.com')
app.values['password'].set('initial-test-value')
app.ui.save_account_button.invoke()
app.use_account()
password_field = app.ui.entries['password']
app.ui.entries['email'].focus_force()
root.update()
password_field.event_generate('<ButtonPress-1>', x=15, y=5)
password_field.event_generate('<ButtonRelease-1>', x=15, y=5)
root.update()
assert password_field.get() == 'initial-test-value'
password_field.event_generate('<KeyPress-x>')
password_field.event_generate('<KeyPress-y>')
assert password_field.get() == 'xy'
app.ui.entries['email'].focus_force()
root.update()
password_field.focus_set()
root.update()
root.clipboard_clear()
root.clipboard_append('saved-secret-for-offline-test')
password_field.event_generate('<<Paste>>')
assert password_field.get() == 'saved-secret-for-offline-test'
assert credentials.get('user@example.com') == 'initial-test-value'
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
assert 'saved-secret-for-offline-test' not in settings.read_text(encoding='utf-8')
app.values['password'].set('replacement-secret')
with patch.object(app, 'save_settings', side_effect=OSError('disk full')), patch('tkinter.messagebox.showerror'):
    app.ui.save_account_button.invoke()
assert credentials.get('user@example.com') == 'saved-secret-for-offline-test'
app.values['email'].set('unavailable@example.com')
with patch.object(credentials, 'set', side_effect=RuntimeError('store unavailable')), patch('tkinter.messagebox.showerror'):
    app.ui.save_account_button.invoke()
assert app.saved_apple_ids == ['user@example.com']
assert 'unavailable@example.com' not in settings.read_text(encoding='utf-8')
app.night_button.invoke()
app.night_button.invoke()
assert json.loads(settings.read_text(encoding='utf-8'))['saved_apple_ids'] == ['user@example.com']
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
failure = 'Apple 初始登录请求返回 -20970，尚未校验密码。请核对 Apple ID 和签名工具版本。'
app.messages.put(('line', json.dumps({'event': 'authentication', 'success': False})))
app.messages.put(('line', json.dumps({'event': 'error', 'text': 'RuntimeError: ' + failure})))
app.messages.put(('exit', 1))
app.poll()
assert app.login_status.get() == '登录失败'
assert app.status.get() == failure
assert app.log.get('1.0', 'end').rstrip().endswith(failure)
assert '"event": "error"' not in app.log.get('1.0', 'end')
assert app.connection_status.get() == '连接正常'
with patch('desktop.subprocess.Popen', return_value=process), patch('desktop.threading.Thread'):
    app.start('login')
app.process = None
app.messages.put(('exit', 0))
app.poll()
assert app.login_status.get() == '登录失败'
assert '-20970' not in app.status.get()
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

# Save a second pairing with a label, then reopen with a different work directory.
app.pairing_menu.invoke('粘贴 XML…')
app.pairing_name.set('测试平板')
app.pairing_editor.delete('1.0', 'end')
app.pairing_editor.insert('1.0', plistlib.dumps(dict(record, UDID='SECONDDEVICE')).decode())
app.pairing_save_button.invoke()
tablet = Path(app.values['pairing_file'].get())
assert app.pairing_display.get() == '测试平板'
assert json.loads(settings.read_text(encoding='utf-8'))['saved_pairings'] == {str(imported): '', str(tablet): '测试平板'}
assert 'SECONDDEVICE' not in settings.read_text(encoding='utf-8') and 'private_key' not in settings.read_text(encoding='utf-8')
second_root = tk.Toplevel(root)
restored = App(second_root, settings_path=settings, credential_store=credentials)
restored.values['work_dir'].set(temporary.name)
assert restored.values['pairing_file'].get() == str(tablet)
assert restored.pairing_display.get() == '测试平板'
assert restored.connection_status.get() == '未检查'
restored.set_connection(True)
if sys.platform.startswith('linux'):
    restored.ui.open_device_pairing_menu()
    root.update()
    restored.ui.close_pairing_menu()
else:
    restored.ui.refresh_saved_pairings()
assert restored.pairing_menu.entrycget('测试平板*', 'accelerator') == '当前使用'
restored.ui.set_busy(True)
assert restored.pairing_menu.entrycget(imported.name, 'state') == 'disabled'
restored.ui.set_busy(False)
restored.pairing_menu.invoke(imported.name)
assert restored.values['pairing_file'].get() == str(imported)
assert restored.pairing_display.get() == imported.name
assert restored.connection_status.get() == '待检查'
assert json.loads(settings.read_text(encoding='utf-8'))['last_pairing_file'] == str(imported)
with patch.object(restored, 'save_settings', side_effect=OSError('disk full')):
    restored.pairing_menu.invoke('测试平板*')
assert restored.pairing_display.get() == '测试平板'
assert '无法保存配对列表' in restored.log.get('1.0', 'end')
assert json.loads(settings.read_text(encoding='utf-8'))['last_pairing_file'] == str(imported)

# Discover pre-upgrade files. A file removed while the menu is open must not change the selection.
legacy = Path(temporary.name) / 'pairing' / 'RemotePairing-legacy.xml'
legacy.parent.mkdir()
legacy.write_bytes(imported.read_bytes())
restored.ui.refresh_saved_pairings()
restored.pairing_menu.invoke(legacy.name)
assert restored.values['pairing_file'].get() == str(legacy)
imported.unlink()
with patch('tkinter.messagebox.showerror') as error:
    restored.pairing_menu.invoke(imported.name)
error.assert_called_once()
assert restored.values['pairing_file'].get() == str(legacy)
legacy.write_text('<plist><dict>', encoding='utf-8')
assert restored.pairing_choices() == {str(tablet): '测试平板'}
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
third_root = tk.Toplevel(root)
reopened = App(third_root, settings_path=settings, credential_store=credentials)
assert not reopened.values['pairing_file'].get()
assert reopened.pairing_display.get() == '选择本设备配对文件'
third_root.destroy()
root.destroy()
temporary.cleanup()
print('Desktop GUI, IPA presets/import/input, night mode, pairing XML and connection indicator passed; no device or account connection attempted')
