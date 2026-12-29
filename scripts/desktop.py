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
    def __init__(self, root):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.ttk, self.root = tk, ttk, root
        self.messages = queue.Queue()
        self.process = None
        root.title('LC Wireless · 无线安装助手')
        root.geometry('850x820')
        root.minsize(750, 680)
        self.values = {key: tk.StringVar(value=value) for key, value in {
            'ipa': '', 'pairing_file': '', 'device_ip': '', 'port': '0', 'mode': 'upgrade',
            'bundle_id': '', 'team_id': '', 'email': '', 'password': '',
            'anisette_server': 'ani.iloader.app', 'work_dir': str(Path.home() / 'LCWireless'),
        }.items()}
        body = ttk.Frame(root, padding=20)
        body.pack(fill='both', expand=True)
        ttk.Label(body, text='LC Wireless', font=('', 23, 'bold')).pack(anchor='w')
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

    def add_rows(self, form, rows):
        ttk = self.ttk
        for index, (label, key, browse) in enumerate(rows):
            ttk.Label(form, text=label).grid(row=index, column=0, sticky='w', padx=(0, 12), pady=4)
            ttk.Entry(form, textvariable=self.values[key], show='•' if key == 'password' else '').grid(row=index, column=1, sticky='ew', pady=4)
            if browse:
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
        self.install_button = ttk.Button(buttons, text='签名并无线安装', command=lambda: self.start('install'))
        self.install_button.pack(side='left', padx=10)
        ttk.Button(buttons, text='取消任务', command=self.cancel).pack(side='right')
        self.status = tk.StringVar(value='选择文件和安装模式，填写设备地址与账号，再点击签名并无线安装。')
        ttk.Label(body, textvariable=self.status, wraplength=780).pack(anchor='w', pady=(0, 8))
        self.log = tk.Text(body, height=10, wrap='word', state='disabled')
        self.log.pack(fill='both', expand=True)
        otp = ttk.Frame(body)
        otp.pack(fill='x', pady=(12, 0))
        ttk.Label(otp, text='双重验证码 / 认证指令').pack(side='left')
        self.otp = tk.StringVar()
        ttk.Entry(otp, textvariable=self.otp, width=24).pack(side='left', padx=10)
        ttk.Button(otp, text='发送', command=self.send_otp).pack(side='left')
        ttk.Label(body, text='安装中取消可能留下已执行的设备变更；再次操作前先检查版本。').pack(anchor='w', pady=(8, 0))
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
        App(root)
        if os.environ.get('LC_WIRELESS_SMOKE') == '1':
            root.after(400, root.destroy)
        root.mainloop()
