"""Open the source GUI without contacting Apple or an iPad."""
from pathlib import Path
import json
import plistlib
import sys
import tempfile
import tkinter as tk
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from desktop import App
from ipa_sources import IPA_PRESETS

root = tk.Tk()
temporary = tempfile.TemporaryDirectory()
settings = Path(temporary.name) / 'settings.json'
app = App(root, settings_path=settings)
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
assert app.log.cget('background') == '#15191f'
assert app.style.lookup('TEntry', 'fieldbackground') == '#15191f'
assert json.loads(settings.read_text()) == {'night_mode': True}
assert app.connection_light.cget('background') == '#20242b'
assert app.style.lookup('Install.TButton', 'background') == '#2563eb'
app.install_button.configure(state='disabled')
assert app.style.lookup('Install.TButton', 'background', ('disabled',)) == '#303741'
app.install_button.configure(state='normal')
root.geometry('900x850')
root.update()
assert app.log.winfo_height() > 0
assert app.log.winfo_rooty() + app.log.winfo_height() < root.winfo_rooty() + root.winfo_height()
for button in app.ipa_buttons.values():
    assert button.winfo_width() >= button.winfo_reqwidth()
    assert button.winfo_rootx() + button.winfo_width() <= root.winfo_rootx() + root.winfo_width()
    assert button.winfo_height() <= 2 * app.ipa_font.metrics('linespace') + 16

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
    assert {'sidestore': 'SideStore', 'livecontainer': 'LC', 'sidekite': 'SideKite'}[family] in app.mode_buttons[0].cget('text')

with patch('tkinter.filedialog.askopenfilename', return_value=''):
    app.ipa_buttons['custom'].invoke()
assert app.ipa_source.get() == 'sidekite-stable'
with patch('tkinter.filedialog.askopenfilename', return_value='/tmp/imported.ipa'):
    app.ipa_buttons['custom'].invoke()
assert app.values['ipa'].get() == '/tmp/imported.ipa'
assert app.ipa_source.get() == 'custom'
app.values['ipa'].set('https://example.invalid/custom.ipa')
assert app.ipa_source.get() == 'custom'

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
assert app.pairing_editor.cget('background') == '#15191f'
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
assert app.pairing_editor.cget('background') == '#ffffff'
app.night_button.invoke()
assert app.pairing_editor.cget('background') == '#15191f'
app.pairing_dialog.destroy()
assert list(imported.parent.glob('*.xml')) == [imported]

app.values['device_ip'].set('192.0.2.1')
app.connection_target = app.current_connection_target()
app.messages.put(('line', json.dumps({'event': 'inspection', 'apps': []})))
app.poll()
assert app.connection_status.get() == '连接正常'
assert app.connection_light.itemcget(app.connection_dot, 'fill') == '#22c55e'
app.night_button.invoke()
assert app.log.cget('background') == '#ffffff'
assert app.style.lookup('Install.TButton', 'background') == '#1d4ed8'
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
second_root = tk.Toplevel(root)
restored = App(second_root, settings_path=settings)
assert restored.night_mode.get()
assert restored.log.cget('background') == '#15191f'
second_root.destroy()
root.destroy()
temporary.cleanup()
print('Desktop GUI, IPA presets/import/input, night mode, pairing XML and connection indicator passed; no device or account connection attempted')
