"""Open the source GUI without contacting Apple or an iPad."""
from pathlib import Path
import sys
import tkinter as tk
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from desktop import App

root = tk.Tk()
app = App(root)
root.update()
assert root.winfo_width() >= 750
assert app.install_button.cget('text') == '签名并无线安装'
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
root.destroy()
print('Desktop GUI opened successfully; no device or account connection attempted')
