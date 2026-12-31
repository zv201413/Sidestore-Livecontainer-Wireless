#!/usr/bin/env python3
"""LC Wireless: desktop signing, Remote Pairing and installation in one application."""
import argparse
import asyncio
import json
import logging
import platform
import os
from pathlib import Path
import queue
import signal
import subprocess
import sys
import threading
import time


def resources():
    return Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[1]))


def signer_path():
    name = 'isidecli.exe' if sys.platform == 'win32' else 'isidecli'
    bundled = resources() / 'bin' / name
    if bundled.exists():
        return bundled
    system = 'windows' if sys.platform == 'win32' else 'macos' if sys.platform == 'darwin' else 'linux'
    arch = 'arm64' if platform.machine().lower() in ('arm64', 'aarch64') else 'x86_64'
    return resources() / 'downloads' / f'isidecli-{system}-{arch}{".exe" if sys.platform == "win32" else ""}'


def worker_command():
    if getattr(sys, 'frozen', False):
        name = 'LCWirelessWorker.exe' if sys.platform == 'win32' else 'LCWirelessWorker'
        return [str(resources() / 'bin' / name)]
    return [sys.executable, str(Path(__file__).resolve()), '--worker']


def emit(event, **data):
    print(json.dumps({'event': event, **data}, ensure_ascii=False), flush=True)


def worker():
    import wireless
    logging.disable(logging.CRITICAL)
    from wifi_connection import load_record
    config = json.loads(sys.stdin.readline())
    record = load_record(config['pairing_file'])
    mode = config.get('mode', 'upgrade')
    if mode not in ('upgrade', 'first-install'):
        raise ValueError('Select upgrade or first-install mode')
    common = dict(pairing_file=config['pairing_file'], device_ip=config['device_ip'],
                  port=int(config.get('port') or 0), bundle_id=config.get('bundle_id') or None,
                  team_id=config.get('team_id') or None, receipt=None)
    emit('stage', text='检查无线连接，自动查找配对端口并读取设备上的应用…')
    inspection = asyncio.run(wireless.run(argparse.Namespace(command='inspect', **common)))
    emit('inspection', **inspection)
    if config['action'] == 'inspect':
        return
    if mode == 'upgrade':
        config['bundle_id'], config['team_id'] = upgrade_identity(
            inspection['apps'], config.get('bundle_id'), config.get('team_id'))
        common.update(bundle_id=config['bundle_id'], team_id=config['team_id'])
        emit('identity', bundle_id=config['bundle_id'], team_id=config['team_id'])
    elif inspection['apps']:
        raise ValueError('LC already exists on this device; select upgrade mode')
    tool = signer_path()
    if not tool.is_file():
        raise ValueError('Missing compiled signer. Download the full desktop package from GitHub Actions.')
    run_dir = Path(config['work_dir']) / (time.strftime('%Y%m%d-%H%M%S') + '-' + str(os.getpid()))
    run_dir.mkdir(mode=0o700, parents=True)
    app = run_dir / 'LiveContainer.app'
    env = os.environ.copy()
    env['APPLE_ID'] = config['email']
    env['APPLE_PASSWORD'] = config.pop('password')
    env.pop('EXPECTED_TEAM_ID', None)
    if config.get('team_id'):
        env['EXPECTED_TEAM_ID'] = config['team_id']
    env['TMPDIR'] = str(run_dir.resolve())
    env['TEMP'] = env['TMPDIR']
    env['TMP'] = env['TMPDIR']
    emit('stage', text='1/4 电脑签名；双重验证出现时，请在下方输入验证码并发送。')
    command = [str(tool), '-L', 'warn', 'sign', config['ipa'], '--output', str(app),
               '--udid', record['UDID'], '--device-name', 'My iPad', '--register-device',
               '--anisette-server', config['anisette_server']]
    code = subprocess.run(command, env=env, stdin=sys.stdin).returncode
    env.pop('APPLE_PASSWORD', None)
    if code:
        raise RuntimeError('Signing failed. Check the Apple account, 2FA and Anisette connection; nothing was installed.')
    emit('stage', text='2/4 核对签名 Team、Bundle ID、设备描述文件和有效期。')
    if mode == 'first-install':
        bundle_id, team_id = wireless.signed_identity(app)
        if config.get('bundle_id') and config['bundle_id'] != bundle_id:
            raise ValueError('Signed Bundle ID differs from the requested app')
        if config.get('team_id') and config['team_id'] != team_id:
            raise ValueError('Signed Team differs from the requested team')
        config.update(bundle_id=bundle_id, team_id=team_id)
        common.update(bundle_id=bundle_id, team_id=team_id)
        emit('identity', bundle_id=bundle_id, team_id=team_id)
    wireless.validate_app(app, config['bundle_id'], config['team_id'], record['UDID'])
    emit('stage', text='3/4 无线首次安装。' if mode == 'first-install' else
         '3/4 建立无线通道，备份小型配置文件并覆盖安装。')
    args = argparse.Namespace(command='install', app=str(app), backup_dir=str(run_dir / 'config-backup'),
                              check_only=False, mode=mode, **common)
    result = asyncio.run(wireless.run(args))
    wireless.private_write(run_dir / 'installation-receipt.json', json.dumps(result, indent=2).encode())
    emit('stage', text='4/4 已核对设备上的安装版本。' if mode == 'first-install' else
         '4/4 已核对设备上的版本与配置文件。')
    emit('complete', work_dir=str(run_dir), **result)


def upgrade_identity(apps, bundle_id=None, team_id=None):
    """Pick an existing app only when the target and signing team are unambiguous."""
    candidates = [app for app in apps if not bundle_id or app['bundle_id'] == bundle_id]
    if not candidates:
        raise ValueError('No existing LC found; select first-install only if the device has no LC')
    if len(candidates) != 1:
        raise ValueError('Multiple LC apps found; select the original Bundle ID in advanced options')
    app = candidates[0]
    old_team = app.get('team_id')
    if old_team and team_id and old_team != team_id:
        raise ValueError('Selected Team differs from the installed app; stop before signing')
    if not (old_team or team_id):
        raise ValueError('Cannot read the original signing Team; enter it in advanced options')
    return app['bundle_id'], old_team or team_id


class App:
    def __init__(self, root, settings_path=None):
        import tkinter as tk
        from tkinter import font, ttk
        self.tk, self.ttk, self.root = tk, ttk, root
        self.messages = queue.Queue()
        self.process = None
        self.connection_target = None
        self.pairing_dialog = None
        self.settings_path = Path(settings_path) if settings_path else Path.home() / 'LCWireless' / 'ui-settings.json'
        try:
            settings = json.loads(self.settings_path.read_text(encoding='utf-8'))
            night_mode = isinstance(settings, dict) and settings.get('night_mode') is True
        except (OSError, ValueError):
            night_mode = False
        self.night_mode = tk.BooleanVar(value=night_mode)
        self.style = ttk.Style(root)
        self.style.theme_use('clam')
        self.action_font = font.nametofont('TkDefaultFont', root=root).copy()
        self.action_font.configure(weight='bold')
        root.title('LC Wireless · 无线安装助手')
        root.geometry('850x820')
        root.minsize(750, 780)
        self.values = {key: tk.StringVar(value=value) for key, value in {
            'ipa': '', 'pairing_file': '', 'device_ip': '', 'port': '0', 'mode': 'upgrade',
            'bundle_id': '', 'team_id': '', 'email': '', 'password': '',
            'anisette_server': 'ani.iloader.app', 'work_dir': str(Path.home() / 'LCWireless'),
        }.items()}
        body = ttk.Frame(root, padding=20)
        body.pack(fill='both', expand=True)
        heading = ttk.Frame(body)
        heading.pack(fill='x')
        ttk.Label(heading, text='LC Wireless', font=('', 23, 'bold')).pack(side='left')
        self.night_button = ttk.Checkbutton(heading, text='夜间模式', variable=self.night_mode,
                                           command=self.toggle_night_mode)
        self.night_button.pack(side='right')
        ttk.Label(body, text='自动检查 → 电脑签名 → 无线安装 → 核验结果', font=('', 12)).pack(anchor='w', pady=(4, 12))
        ttk.Label(body, text='选择 IPA 和本设备配对文件，填写设备地址及账号；软件自动检查、签名和无线安装。').pack(anchor='w')
        modes = ttk.Frame(body)
        modes.pack(fill='x', pady=(8, 0))
        self.mode_buttons = [ttk.Radiobutton(modes, text=label, variable=self.values['mode'],
                                           value=mode, command=self.mode_changed)
                             for label, mode in [('覆盖更新已有 LC', 'upgrade'),
                                                 ('首次无线安装（已有配对文件）', 'first-install')]]
        for button in self.mode_buttons:
            button.pack(side='left', padx=(0, 16))
        form = ttk.Frame(body)
        form.pack(fill='x', pady=12)
        form.columnconfigure(1, weight=1)
        rows = [('IPA 一体包', 'ipa', 'file'), ('Remote Pairing 文件', 'pairing_file', 'file'),
                ('设备 Wi-Fi 地址', 'device_ip', None),
                ('签名 Apple ID', 'email', None), ('Apple 账户密码', 'password', None)]
        self.add_rows(form, rows)
        self.advanced = ttk.Frame(body)
        self.advanced.columnconfigure(1, weight=1)
        advanced_rows = [('应用 Bundle ID（通常自动）', 'bundle_id', None),
                         ('签名 Team ID（通常自动）', 'team_id', None),
                         ('配对端口（0 = 自动）', 'port', None),
                         ('电脑 Anisette 服务器', 'anisette_server', None),
                         ('备份与结果目录', 'work_dir', 'dir')]
        self.add_rows(self.advanced, advanced_rows)
        ttk.Button(body, text='高级选项（应用标识、端口、服务器）', command=self.toggle_advanced).pack(anchor='w')
        self.advanced_anchor = ttk.Label(body, text='更新请用原签名账号。首次安装也需本设备的有效 Remote Pairing。')
        self.advanced_anchor.pack(anchor='w', pady=(8, 0))
        self.add_controls(body)
        self.apply_theme()
        for key in ('pairing_file', 'device_ip', 'port'):
            self.values[key].trace_add('write', self.connection_changed)

    def apply_theme(self):
        dark = self.night_mode.get()
        bg, fg = ('#20242b', '#edf0f5') if dark else ('#f2f3f5', '#20242b')
        field = '#15191f' if dark else '#ffffff'
        button = '#303741' if dark else '#e4e8ed'
        active = '#414e60' if dark else '#d3ddeb'
        border = '#586372' if dark else '#aab3bf'
        disabled = '#9da7b5' if dark else '#687382'
        self.root.configure(background=bg)
        self.style.configure('.', background=bg, foreground=fg, fieldbackground=field,
                             bordercolor=border, lightcolor=border, darkcolor=border,
                             selectbackground='#315e9e', selectforeground='#ffffff')
        self.style.configure('TButton', background=button, padding=(7, 4))
        self.style.map('TButton', background=[('disabled', bg), ('pressed', active), ('active', active)],
                       foreground=[('disabled', disabled)])
        self.style.configure('TMenubutton', background=button, padding=(7, 4), arrowcolor=fg)
        self.style.map('TMenubutton', background=[('disabled', bg), ('pressed', active), ('active', active)],
                       foreground=[('disabled', disabled)], arrowcolor=[('disabled', disabled)])
        accent = '#2563eb' if dark else '#1d4ed8'
        self.style.configure('Install.TButton', background=accent, foreground='#ffffff',
                             font=self.action_font, padding=(14, 7), bordercolor=accent,
                             lightcolor=accent, darkcolor=accent, focuscolor='#ffffff')
        self.style.map('Install.TButton',
                       background=[('disabled', button), ('pressed', '#1e3a8a'), ('active', '#1e40af')],
                       foreground=[('disabled', disabled), ('!disabled', '#ffffff')],
                       bordercolor=[('disabled', border), ('!disabled', accent)],
                       lightcolor=[('disabled', border), ('!disabled', accent)],
                       darkcolor=[('disabled', border), ('!disabled', accent)])
        self.style.configure('TEntry', insertcolor=fg, padding=2)
        self.style.map('TEntry', fieldbackground=[('disabled', button), ('readonly', button)],
                       foreground=[('disabled', disabled)])
        for name in ('TCheckbutton', 'TRadiobutton'):
            self.style.configure(name, indicatorbackground=field, indicatorforeground=fg)
            self.style.map(name, background=[('active', bg)], foreground=[('disabled', disabled)],
                           indicatorbackground=[('disabled', button), ('active', active)])
        self.log.configure(background=field, foreground=fg, insertbackground=fg,
                           selectbackground='#315e9e', selectforeground='#ffffff',
                           highlightbackground=border, highlightcolor=border, relief='flat',
                           highlightthickness=1)
        self.connection_light.configure(background=bg)
        self.pairing_menu.configure(background=button, foreground=fg, activebackground=active,
                                    activeforeground=fg, disabledforeground=disabled, selectcolor=fg)
        if self.pairing_dialog is not None and self.pairing_dialog.winfo_exists():
            self.pairing_dialog.configure(background=bg)
            self.pairing_editor.configure(background=field, foreground=fg, insertbackground=fg,
                                          selectbackground='#315e9e', selectforeground='#ffffff',
                                          highlightbackground=border, highlightcolor=border)

    def toggle_night_mode(self):
        self.apply_theme()
        try:
            self.settings_path.parent.mkdir(parents=True, exist_ok=True)
            self.settings_path.write_text(json.dumps({'night_mode': self.night_mode.get()}), encoding='utf-8')
        except OSError:
            self.append('夜间模式已切换，但无法保存偏好；下次启动将使用默认模式。')

    def pairing_source(self):
        source = self.values['pairing_file'].get().strip()
        if not source:
            raise ValueError('请先选择本设备的 Remote Pairing 文件。')
        return Path(source)

    def export_pairing_xml(self):
        from tkinter import filedialog, messagebox
        from wifi_connection import export_record_xml, record_xml
        try:
            source = self.pairing_source()
            record_xml(source)
            destination = filedialog.asksaveasfilename(
                parent=self.root, title='导出 Remote Pairing XML',
                initialfile=source.stem + '.xml', defaultextension='.xml',
                filetypes=[('XML 配对文件', '*.xml'), ('XML plist', '*.plist'), ('所有文件', '*.*')])
            if not destination:
                return
            output = export_record_xml(source, destination)
        except (OSError, ValueError, TypeError) as exc:
            messagebox.showerror('无法导出 XML', str(exc), parent=self.root)
            return
        self.values['pairing_file'].set(str(output))
        self.append('已导出并选用 XML 配对文件：' + str(output))

    def copy_pairing_xml(self):
        from tkinter import messagebox
        from wifi_connection import record_xml
        try:
            xml = record_xml(self.pairing_source()).decode('utf-8')
            self.root.clipboard_clear()
            self.root.clipboard_append(xml)
        except (OSError, ValueError, TypeError, self.tk.TclError) as exc:
            messagebox.showerror('无法复制 XML', str(exc), parent=self.root)
            return
        self.append('已复制 XML，可粘贴保存为 .xml 或 .plist 配对文件。')

    def paste_pairing_xml(self):
        tk, ttk = self.tk, self.ttk
        if self.pairing_dialog is not None and self.pairing_dialog.winfo_exists():
            self.pairing_dialog.lift()
            self.pairing_editor.focus_set()
            return
        dialog = self.pairing_dialog = tk.Toplevel(self.root)
        dialog.title('粘贴 Remote Pairing XML')
        dialog.geometry('720x480')
        dialog.minsize(560, 360)
        dialog.transient(self.root)
        body = ttk.Frame(dialog, padding=16)
        body.pack(fill='both', expand=True)
        ttk.Label(body, text='粘贴本设备的完整 Remote Pairing XML，点击“保存并使用”即可。').pack(anchor='w')
        ttk.Label(body, text='软件会验证内容、自动保存到本机并选用，无需手动新建文件。').pack(anchor='w', pady=(4, 12))
        self.pairing_error = tk.StringVar()
        controls = ttk.Frame(body)
        controls.pack(side='bottom', fill='x', pady=(12, 0))
        self.pairing_clipboard_button = ttk.Button(controls, text='从剪贴板粘贴', command=self.fill_pairing_from_clipboard)
        self.pairing_clipboard_button.pack(side='left')
        self.pairing_save_button = ttk.Button(controls, text='保存并使用', style='Install.TButton',
                                              command=self.save_pasted_pairing)
        self.pairing_save_button.pack(side='right')
        ttk.Button(controls, text='取消', command=dialog.destroy).pack(side='right', padx=8)
        ttk.Label(body, textvariable=self.pairing_error, wraplength=660).pack(side='bottom', fill='x', pady=(8, 0))
        editor = ttk.Frame(body)
        editor.pack(fill='both', expand=True)
        scrollbar = ttk.Scrollbar(editor)
        scrollbar.pack(side='right', fill='y')
        self.pairing_editor = tk.Text(editor, wrap='word', undo=True, relief='flat',
                                      highlightthickness=1, yscrollcommand=scrollbar.set)
        self.pairing_editor.pack(fill='both', expand=True)
        scrollbar.configure(command=self.pairing_editor.yview)
        self.apply_theme()
        try:
            clipboard = self.root.clipboard_get()
        except tk.TclError:
            clipboard = ''
        if clipboard.lstrip('\ufeff \t\r\n').startswith('<'):
            self.pairing_editor.insert('1.0', clipboard)
        dialog.bind('<Escape>', lambda _: dialog.destroy())
        dialog.grab_set()
        self.pairing_editor.focus_set()

    def fill_pairing_from_clipboard(self):
        try:
            text = self.root.clipboard_get()
        except self.tk.TclError:
            self.pairing_error.set('剪贴板中没有文本，请在输入框中粘贴完整 XML。')
            return
        self.pairing_editor.delete('1.0', 'end')
        self.pairing_editor.insert('1.0', text)
        self.pairing_error.set('')
        self.pairing_editor.focus_set()

    def save_pasted_pairing(self):
        from wifi_connection import import_record_xml
        try:
            directory = self.values['work_dir'].get().strip()
            if not directory:
                raise ValueError('请在高级选项中填写“备份与结果目录”。')
            output = import_record_xml(self.pairing_editor.get('1.0', 'end-1c'), Path(directory) / 'pairing')
        except (OSError, ValueError, TypeError) as exc:
            self.pairing_error.set(str(exc))
            return
        self.values['pairing_file'].set(str(output))
        self.append('已保存并选用粘贴的 XML 配对文件：' + str(output))
        self.pairing_dialog.destroy()

    def current_connection_target(self):
        return tuple(self.values[key].get().strip() for key in ('pairing_file', 'device_ip', 'port'))

    def set_connection(self, connected, text=None):
        self.connection_light.itemconfigure(self.connection_dot, fill='#22c55e' if connected else '#ef4444')
        self.connection_status.set(text or ('连接正常' if connected else '未连接'))

    def connection_changed(self, *_):
        self.set_connection(False, '待检查')

    def add_rows(self, form, rows):
        ttk = self.ttk
        for index, (label, key, browse) in enumerate(rows):
            ttk.Label(form, text=label).grid(row=index, column=0, sticky='w', padx=(0, 12), pady=4)
            ttk.Entry(form, textvariable=self.values[key], show='•' if key == 'password' else '').grid(row=index, column=1, sticky='ew', pady=4)
            if browse:
                if key == 'pairing_file':
                    self.pairing_menu = self.tk.Menu(self.root, tearoff=False)
                    self.pairing_menu.add_command(label='选择配对文件…', command=lambda: self.browse('pairing_file', 'file'))
                    self.pairing_menu.add_command(label='粘贴 XML…', command=self.paste_pairing_xml)
                    self.pairing_menu.add_separator()
                    self.pairing_menu.add_command(label='导出 XML…', command=self.export_pairing_xml)
                    self.pairing_menu.add_command(label='复制 XML', command=self.copy_pairing_xml)
                    self.pairing_button = ttk.Menubutton(form, text='选择 / 管理', menu=self.pairing_menu)
                    self.pairing_button.grid(row=index, column=2, padx=(8, 0))
                else:
                    ttk.Button(form, text='选择…', command=lambda k=key, b=browse: self.browse(k, b)).grid(row=index, column=2, padx=(8, 0))

    def mode_changed(self):
        self.values['bundle_id'].set('')
        self.values['team_id'].set('')

    def toggle_advanced(self):
        if self.advanced.winfo_manager():
            self.advanced.pack_forget()
        else:
            self.advanced.pack(fill='x', before=self.advanced_anchor, pady=8)

    def add_controls(self, body):
        tk, ttk, root = self.tk, self.ttk, self.root
        ttk.Label(body, text='密码只用于本次进程。配对文件、备份和回执留在本机。').pack(anchor='w')
        buttons = ttk.Frame(body)
        buttons.pack(fill='x', pady=12)
        self.inspect_button = ttk.Button(buttons, text='检查无线连接 / 读取原应用', command=lambda: self.start('inspect'))
        self.inspect_button.pack(side='left')
        connection = ttk.Frame(buttons)
        connection.pack(side='left', padx=(8, 0))
        self.connection_light = tk.Canvas(connection, width=16, height=16, highlightthickness=0)
        self.connection_light.pack(side='left')
        self.connection_dot = self.connection_light.create_oval(3, 3, 13, 13, fill='#ef4444', outline='')
        self.connection_status = tk.StringVar(value='未检查')
        ttk.Label(connection, textvariable=self.connection_status).pack(side='left', padx=(4, 0))
        self.install_button = ttk.Button(buttons, text='签名并无线安装', style='Install.TButton',
                                        command=lambda: self.start('install'))
        self.install_button.pack(side='left', padx=10)
        ttk.Button(buttons, text='取消任务', command=self.cancel).pack(side='right')
        self.status = tk.StringVar(value='选择文件和安装模式，填写设备地址与账号，再点击签名并无线安装。')
        ttk.Label(body, textvariable=self.status, wraplength=780).pack(anchor='w', pady=(0, 8))
        footer = ttk.Frame(body)
        footer.pack(side='bottom', fill='x')
        otp = ttk.Frame(footer)
        otp.pack(fill='x', pady=(12, 0))
        ttk.Label(otp, text='双重验证码 / 认证指令').pack(side='left')
        self.otp = tk.StringVar()
        ttk.Entry(otp, textvariable=self.otp, width=24).pack(side='left', padx=10)
        ttk.Button(otp, text='发送', command=self.send_otp).pack(side='left')
        ttk.Label(footer, text='安装中取消可能留下已执行的设备变更；再次操作前先检查版本。').pack(anchor='w', pady=(8, 0))
        self.log = tk.Text(body, height=6, wrap='word', state='disabled')
        self.log.pack(fill='both', expand=True)
        root.after(100, self.poll)
        root.protocol('WM_DELETE_WINDOW', self.close)

    def browse(self, key, kind):
        from tkinter import filedialog
        value = filedialog.askdirectory() if kind == 'dir' else filedialog.askopenfilename()
        if value:
            self.values[key].set(value)

    def append(self, text):
        self.log.configure(state='normal')
        self.log.insert('end', text.rstrip() + '\n')
        self.log.see('end')
        self.log.configure(state='disabled')

    def start(self, action):
        from tkinter import messagebox
        if self.process and self.process.poll() is None:
            return
        config = {k: v.get().strip() if k != 'password' else v.get() for k, v in self.values.items()}
        required = ['pairing_file', 'device_ip']
        if action == 'install':
            required += ['ipa', 'email', 'password', 'work_dir']
        if any(not config[k] for k in required):
            messagebox.showerror('填写信息', '请填写必需项并选好文件。')
            return
        if action == 'install':
            prompt = ('首次无线安装：设备必须已配对且允许开发者应用。\n软件会检查设备，已有 LC 时停止，请改选覆盖更新。'
                      if config['mode'] == 'first-install' else
                      '将自动读取原 LC，使用所填账号签名并覆盖更新。\n请确认已导出重要客体数据；自动备份仅包含小型配置文件。')
            if not messagebox.askokcancel('确认无线安装', prompt):
                return
        config['action'] = action
        command = worker_command()
        kwargs = {'start_new_session': True} if os.name != 'nt' else {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', **kwargs)
        self.process.stdin.write(json.dumps(config) + '\n')
        self.process.stdin.flush()
        self.connection_target = self.current_connection_target()
        self.set_connection(False, '检查中')
        self.values['password'].set('')
        self.inspect_button.configure(state='disabled')
        self.install_button.configure(state='disabled')
        for button in self.mode_buttons:
            button.configure(state='disabled')
        self.status.set('任务进行中…')
        process = self.process
        def read():
            for line in process.stdout:
                self.messages.put(('line', line))
            self.messages.put(('exit', process.wait()))
        threading.Thread(target=read, daemon=True).start()

    def poll(self):
        try:
            while True:
                kind, value = self.messages.get_nowait()
                if kind == 'exit':
                    self.inspect_button.configure(state='normal')
                    self.install_button.configure(state='normal')
                    for button in self.mode_buttons:
                        button.configure(state='normal')
                    if value:
                        self.set_connection(False, '任务失败')
                        self.status.set('任务未完成，请查看日志；如已开始安装，先检查设备版本。')
                    elif '已完成' not in self.status.get():
                        self.status.set('无线检查完成，请核对原应用和签名 Team。')
                    continue
                try:
                    event = json.loads(value)
                except ValueError:
                    self.append(value)
                    continue
                if event.get('event') == 'stage':
                    self.status.set(event['text'])
                    self.append(event['text'])
                elif event.get('event') == 'inspection':
                    if self.connection_target == self.current_connection_target():
                        self.set_connection(True)
                    else:
                        self.set_connection(False, '信息已更改')
                    apps = event['apps']
                    if len(apps) == 1 and self.values['mode'].get() == 'upgrade':
                        self.values['bundle_id'].set(apps[0]['bundle_id'])
                        if apps[0].get('team_id'):
                            self.values['team_id'].set(apps[0]['team_id'])
                    self.append(json.dumps(apps, ensure_ascii=False, indent=2))
                    if not apps:
                        self.append('未找到 LiveContainer；设备已有有效配对文件时，可选择首次无线安装。')
                elif event.get('event') == 'identity':
                    self.values['bundle_id'].set(event['bundle_id'])
                    self.values['team_id'].set(event['team_id'])
                    self.append('安装目标：' + event['bundle_id'] + ' · Team ' + event['team_id'])
                elif event.get('event') == 'complete':
                    self.status.set('已完成无线安装：' + event['new_version'])
                    self.append('备份与回执：' + event['work_dir'])
                    self.append('请在设备上打开 LC，核对配对、登录原签名账号，并手动 Refresh 验证续签。')
                    self.append(json.dumps(event, ensure_ascii=False, indent=2))
                else:
                    self.append(value)
        except queue.Empty:
            pass
        self.root.after(100, self.poll)

    def send_otp(self):
        from tkinter import messagebox
        if self.process and self.process.poll() is None and self.otp.get().strip():
            try:
                self.process.stdin.write(self.otp.get().strip() + '\n')
                self.process.stdin.flush()
                self.otp.set('')
                self.append('已发送认证输入。')
            except (BrokenPipeError, OSError):
                messagebox.showerror('任务已结束', '当前进程已关闭，请检查日志。')

    def cancel(self):
        if self.process and self.process.poll() is None:
            self.set_connection(False, '已取消')
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(self.process.pid), '/T', '/F'], capture_output=True)
            else:
                os.killpg(self.process.pid, signal.SIGTERM)
            self.status.set('已请求取消；先检查设备版本，再决定是否重试。')

    def close(self):
        self.cancel()
        self.root.destroy()


if __name__ == '__main__':
    if '--worker' in sys.argv:
        try:
            worker()
        except Exception as exc:
            emit('error', text=f'{type(exc).__name__}: {exc}')
            sys.exit(1)
    else:
        import tkinter as tk
        root = tk.Tk()
        app = App(root)
        if os.environ.get('LC_WIRELESS_SMOKE') == '1':
            import plistlib
            import tempfile
            from wifi_connection import load_record
            with tempfile.TemporaryDirectory() as directory:
                app.night_mode.set(True)
                app.apply_theme()
                app.values['work_dir'].set(directory)
                app.pairing_menu.invoke('粘贴 XML…')
                fixture = {'UDID': 'SMOKE-DEVICE', 'identifier': 'smoke-host',
                           'private_key': b'smoke-private', 'public_key': b'smoke-public'}
                app.pairing_editor.delete('1.0', 'end')
                app.pairing_editor.insert('1.0', plistlib.dumps(fixture).decode('utf-8'))
                app.pairing_save_button.invoke()
                assert load_record(app.values['pairing_file'].get()) == fixture
                assert not app.pairing_dialog.winfo_exists()
            root.after(400, root.destroy)
        root.mainloop()
