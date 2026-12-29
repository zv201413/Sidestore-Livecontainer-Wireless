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
root.destroy()
print('Desktop GUI opened successfully; no device or account connection attempted')
