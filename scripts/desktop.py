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
import re
import signal
import subprocess
import sys
import threading
import time
from ipa_sources import IPA_PRESETS, app_family, ipa_info, prepare_ipa, source_family
from anisette_settings import default_anisette_server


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
    # The worker's pipe can use a legacy encoding even when the GUI reads UTF-8.
    print(json.dumps({'event': event, **data}), flush=True)


def worker():
    config = json.loads(sys.stdin.readline())
    if config['action'] == 'login':
        authenticate(config)
        return
    import wireless
    logging.disable(logging.CRITICAL)
    from wifi_connection import load_record
    record = load_record(config['pairing_file'])
    mode = config.get('mode', 'upgrade')
    if mode not in ('upgrade', 'first-install'):
        raise ValueError('Select upgrade or first-install mode')
    family = config.get('app_family', 'livecontainer')
    if config['action'] != 'inspect':
        run_dir = Path(config['work_dir']) / (time.strftime('%Y%m%d-%H%M%S') + '-' + str(os.getpid()))
        run_dir.mkdir(mode=0o700, parents=True)
        config['ipa'] = str(prepare_ipa(config['ipa'], run_dir, lambda text: emit('stage', text=text)))
        family = app_family(ipa_info(config['ipa']))
        if config.get('app_family') and config['app_family'] != family:
            config['bundle_id'], config['team_id'] = '', ''
    common = dict(pairing_file=config['pairing_file'], device_ip=config['device_ip'],
                  port=int(config.get('port') or 0), bundle_id=config.get('bundle_id') or None,
                  team_id=config.get('team_id') or None, receipt=None, app_family=family)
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
        raise ValueError('The selected app already exists on this device; select upgrade mode')
    tool = signer_path()
    if not tool.is_file():
        raise ValueError('Missing compiled signer. Download the full desktop package from GitHub Actions.')
    app = run_dir / {'livecontainer': 'LiveContainer.app', 'sidestore': 'SideStore.app',
                     'sidekite': 'SideKite.app'}.get(family, 'Application.app')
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
    run_signer(command, env, verify_only=False)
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


def authenticate(config):
    tool = signer_path()
    if not tool.is_file():
        raise ValueError('Missing compiled signer. Download the full desktop package.')
    env = os.environ.copy()
    env.update(APPLE_ID=config['email'], APPLE_PASSWORD=config.pop('password'))
    emit('stage', text='正在验证 Apple ID；需要双重验证时，请在下方输入验证码并发送。')
    command = [str(tool), '-L', 'warn', 'auth', 'login', '--verify-only',
               '--anisette-server', config['anisette_server']]
    run_signer(command, env, verify_only=True)


def run_signer(command, env, *, verify_only):
    """Stream signer diagnostics without replaying a login, 2FA challenge or signing job."""
    env['NO_COLOR'] = '1'
    env.pop('DEBUG_SENSITIVE', None)
    process = subprocess.Popen(command, env=env, stdin=sys.stdin, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    password = env.pop('APPLE_PASSWORD')
    email = env.pop('APPLE_ID')
    phase = None
    rejected = False
    unavailable = False
    challenge_seen = False
    for line in process.stdout:
        line = re.sub(r'[\x1b␛]\[[0-9;]*m', '', line.rstrip('\r\n'))
        retry = re.search(r'GrandSlam init HTTP 503, retrying in (\d+)s \((\d+/\d+)\)', line)
        if retry:
            emit('stage', text=f'Apple 初始登录请求收到 HTTP 503，{retry[1]} 秒后重试（{retry[2]}）。')
            continue
        if 'initial login request' in line:
            phase = '初始登录请求'
        elif 'proof login request' in line:
            phase = '密码证明请求'
        elif 'app token request' in line:
            phase = '开发者会话请求'
        if 'Failed to login again' in line:
            challenge_seen = True
        if phase == '初始登录请求' and 'HTTP status server error (503' in line:
            unavailable = True
        if re.search(r'\bAuth error -20970\b', line):
            rejected = True
            continue
        if 'Enter the 2FA code sent to' in line or 'most recently attempted 2FA Method failed' in line:
            challenge_seen = True
            emit('auth_challenge' if verify_only else 'stage', text='需要 Apple 双重验证码，请在下方输入并发送。')
        if password:
            line = line.replace(password, '[密码已隐藏]')
        if email:
            line = line.replace(email, '[账号已隐藏]')
        emit('auth_output', text=line)
    success = process.wait() == 0
    if verify_only:
        emit('authentication', success=success)
    if not success:
        if rejected:
            if phase == '初始登录请求' and not challenge_seen:
                raise RuntimeError('Apple 初始登录请求返回 -20970，尚未校验密码。请核对 Apple ID 和签名工具版本。')
            if challenge_seen and phase in ('初始登录请求', '密码证明请求'):
                phase = '双重验证后重新登录的' + phase
            raise RuntimeError(f'Apple {phase or "认证"}返回 -20970，请核对账号和登录阶段。')
        if unavailable:
            phase = '双重验证后重新登录' if challenge_seen else '初始登录请求'
            detail = '' if challenge_seen else '，尚未校验密码'
            raise RuntimeError(f'Apple {phase}收到 HTTP 503{detail}。请稍后重试。'
                               '若持续出现，请检查网络、代理和 Anisette 客户端信息。')
        if verify_only:
            raise RuntimeError('Apple 认证未通过；请查看上方账号、双重验证或网络错误。')
        raise RuntimeError('电脑签名失败，尚未安装应用。请查看上方错误。')


def upgrade_identity(apps, bundle_id=None, team_id=None):
    """Pick an existing app only when the target and signing team are unambiguous."""
    candidates = [app for app in apps if not bundle_id or app['bundle_id'] == bundle_id]
    if not candidates:
        raise ValueError('No existing target app found; select first-install only for a new app')
    if len(candidates) != 1:
        raise ValueError('Multiple target apps found; select the original Bundle ID in advanced options')
    app = candidates[0]
    old_team = app.get('team_id')
    if old_team and team_id and old_team != team_id:
        raise ValueError('Selected Team differs from the installed app; stop before signing')
    if not (old_team or team_id):
        raise ValueError('Cannot read the original signing Team; enter it in advanced options')
    return app['bundle_id'], old_team or team_id


def valid_saved_pairing(path):
    from wifi_connection import load_record
    try:
        file = Path(path)
        if not file.is_file() or file.is_symlink():
            return False
        load_record(file)
    except (OSError, ValueError, TypeError):
        return False
    return True


class App:
    def __init__(self, root, settings_path=None, credential_store=None):
        import tkinter as tk
        from tkinter import font, ttk
        from desktop_ui import DesktopUI
        from saved_credentials import CredentialStore
        self.tk, self.ttk, self.root = tk, ttk, root
        self.messages = queue.Queue()
        self.process = None
        self.active_action = None
        self.task_error = None
        self.login_status = tk.StringVar(value='未登录')
        self.connection_target = None
        self.pairing_dialog = None
        self.settings_path = Path(settings_path) if settings_path else Path.home() / 'LCWireless' / 'ui-settings.json'
        try:
            settings = json.loads(self.settings_path.read_text(encoding='utf-8'))
            if not isinstance(settings, dict):
                settings = {}
        except (OSError, ValueError):
            settings = {}
        self.settings = settings
        saved = settings.get('saved_pairings')
        self.saved_pairings = {}
        if isinstance(saved, dict):
            for path, name in saved.items():
                if (Path(path).is_absolute() and Path(path).match('RemotePairing-*.xml')
                        and isinstance(name, str) and name.isprintable()):
                    self.saved_pairings[path] = name
        pairing = settings.get('last_pairing_file')
        if not isinstance(pairing, str) or pairing not in self.saved_pairings or not valid_saved_pairing(pairing):
            pairing = ''
        raw_ids = settings.get('saved_apple_ids', [])
        self.saved_apple_ids = []
        if isinstance(raw_ids, list):
            for value in raw_ids:
                if isinstance(value, str) and value.strip() and not any(
                        value.strip().casefold() == email.casefold() for email in self.saved_apple_ids):
                    self.saved_apple_ids.append(value.strip())
        last = settings.get('last_apple_id', '')
        last = next((email for email in self.saved_apple_ids if isinstance(last, str)
                     and email.casefold() == last.casefold()), '')
        self.credential_store = credential_store if credential_store is not None else CredentialStore()
        self.night_mode = tk.BooleanVar(value=settings.get('night_mode') is True)
        self.style = ttk.Style(root)
        self.style.theme_use('clam')
        self.action_font = font.nametofont('TkDefaultFont', root=root).copy()
        self.action_font.configure(weight='bold')
        self.ipa_font = font.nametofont('TkDefaultFont', root=root).copy()
        size = self.ipa_font.cget('size')
        self.ipa_font.configure(size=max(8, size - 1) if size > 0 else min(-10, size + 1), weight='normal')
        root.title('LC Wireless · 无线安装助手')
        root.geometry('1200x850')
        self.values = {key: tk.StringVar(value=value) for key, value in {
            'ipa': '', 'pairing_file': pairing, 'device_ip': '', 'port': '0', 'mode': 'upgrade',
            'bundle_id': '', 'team_id': '', 'email': last, 'password': '',
            'anisette_server': default_anisette_server(settings), 'work_dir': str(Path.home() / 'LCWireless'),
        }.items()}
        self.ipa_source = tk.StringVar(value='custom')
        self.source_details_visible = tk.BooleanVar(value=False)
        self.selected_family = 'livecontainer'
        self.extra_entries = []
        self.ui = DesktopUI(self, resources())
        for key in ('email', 'password', 'anisette_server'):
            self.values[key].trace_add('write', self.credentials_changed)
        self.apply_theme()
        self.values['ipa'].trace_add('write', self.ipa_changed)
        self.ipa_changed()
        for key in ('pairing_file', 'device_ip', 'port'):
            self.values[key].trace_add('write', self.connection_changed)
        root.update_idletasks()
        minimum_width = self.ui.sidebar_width + 20 + 32 + 32 + 3 * (
            max(button.winfo_reqwidth() for button in self.ipa_buttons.values()) + 8)
        panels = self.ui.panels
        main_height = sum(panel.winfo_reqheight() for panel in panels[2:4]) + 32
        log_height = panels[4].content.winfo_reqheight() + 32
        source_height = self.source_details.winfo_reqheight() + 10
        root.minsize(max(980, minimum_width), max(800, main_height + log_height + source_height + 110))
        root.after(100, self.poll)
        root.protocol('WM_DELETE_WINDOW', self.close)

    def task_running(self):
        return self.process is not None and self.process.poll() is None

    def credentials_changed(self, *_):
        self.login_status.set('未登录')

    def login(self):
        if self.task_running():
            return
        email = self.values['email'].get().strip()
        selected = self.ui.selected_account()
        if selected and (not email or (email.casefold() == selected.casefold()
                                      and not self.values['password'].get())):
            if not self.use_account():
                return
        self.start('login')

    def apply_theme(self):
        self.ui.apply_theme()

    def save_settings(self):
        import tempfile
        self.settings_path.parent.mkdir(parents=True, exist_ok=True)
        data = dict(self.settings)
        email = self.values['email'].get().strip()
        pairing = self.values['pairing_file'].get()
        data.update(night_mode=self.night_mode.get(), saved_apple_ids=list(self.saved_apple_ids),
                    saved_pairings=dict(self.saved_pairings),
                    last_pairing_file=pairing if pairing in self.saved_pairings else '',
                    anisette_server=self.values['anisette_server'].get().strip(),
                    last_apple_id=next((saved for saved in self.saved_apple_ids
                                       if saved.casefold() == email.casefold()), ''))
        fd, name = tempfile.mkstemp(prefix='.ui-settings-', dir=self.settings_path.parent)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as output:
                json.dump(data, output, ensure_ascii=False)
            os.replace(name, self.settings_path)
            self.settings = data
        finally:
            Path(name).unlink(missing_ok=True)

    def toggle_night_mode(self):
        self.apply_theme()
        try:
            self.save_settings()
        except OSError:
            self.append('夜间模式已切换，但无法保存偏好。')

    def save_account(self):
        from tkinter import messagebox
        if self.task_running():
            return
        email, password = self.values['email'].get().strip(), self.values['password'].get()
        if not email or any(character.isspace() for character in email):
            messagebox.showerror('保存账号', '请填写有效的 Apple ID。', parent=self.root)
            return
        try:
            previous = self.credential_store.get(email)
            password = password or previous
            if not password:
                messagebox.showerror('保存账号', '请填写账号密码后保存。', parent=self.root)
                return
            self.credential_store.set(email, password)
        except Exception:
            messagebox.showerror('无法保存密码', '无法访问系统凭据存储，请解锁系统钥匙串后重试。', parent=self.root)
            return
        old_ids = list(self.saved_apple_ids)
        if not any(saved.casefold() == email.casefold() for saved in self.saved_apple_ids):
            self.saved_apple_ids.append(email)
        try:
            self.save_settings()
        except OSError:
            self.saved_apple_ids = old_ids
            try:
                self.credential_store.set(email, previous) if previous is not None else self.credential_store.delete(email)
            except Exception:
                pass
            messagebox.showerror('保存失败', '无法保存账号列表，请检查设置目录权限。', parent=self.root)
            return
        self.ui.refresh_accounts(email)
        self.apply_theme()
        self.append('已保存账号与密码。')

    def use_account(self):
        from tkinter import messagebox
        if self.task_running():
            return
        email = self.ui.selected_account()
        if email is None:
            return
        try:
            password = self.credential_store.get(email)
        except Exception:
            messagebox.showerror('无法载入账号', '无法访问系统凭据存储，请解锁系统钥匙串后重试。', parent=self.root)
            return
        if password is None:
            messagebox.showerror('缺少保存的密码', '请重新填写密码并保存账号。', parent=self.root)
            return
        self.values['email'].set(email)
        self.values['password'].set(password)
        try:
            self.save_settings()
        except OSError:
            self.append('账号凭据已载入，但无法保存选择偏好。')
        self.append('已载入保存的账号凭据，尚未进行 Apple 认证。')
        return True

    def delete_account(self):
        from tkinter import messagebox
        if self.task_running():
            return
        email = self.ui.selected_account()
        if email is None:
            return
        try:
            password = self.credential_store.get(email)
            self.credential_store.delete(email)
        except Exception:
            messagebox.showerror('无法删除账号', '无法访问系统凭据存储，请解锁系统钥匙串后重试。', parent=self.root)
            return
        old_ids = list(self.saved_apple_ids)
        self.saved_apple_ids = [saved for saved in old_ids if saved.casefold() != email.casefold()]
        try:
            self.save_settings()
        except OSError:
            self.saved_apple_ids = old_ids
            try:
                if password is not None:
                    self.credential_store.set(email, password)
            except Exception:
                pass
            messagebox.showerror('删除失败', '无法更新账号列表，请检查设置目录权限。', parent=self.root)
            return
        if self.values['email'].get().strip().casefold() == email.casefold():
            self.values['email'].set('')
            self.values['password'].set('')
        self.ui.refresh_accounts()
        self.apply_theme()
        self.append('已删除保存的账号与密码。')

    def pairing_choices(self):
        # Older versions saved the XML in the work directory without indexing it.
        choices = dict(self.saved_pairings)
        directory = self.values['work_dir'].get().strip()
        if directory:
            try:
                for file in (Path(directory).absolute() / 'pairing').glob('RemotePairing-*.xml'):
                    choices.setdefault(str(file), '')
            except (OSError, ValueError):
                pass
        return {path: name for path, name in choices.items() if valid_saved_pairing(path)}

    def use_saved_pairing(self, path):
        from tkinter import messagebox
        if self.task_running():
            return
        if not valid_saved_pairing(path):
            messagebox.showerror('无法使用配对文件', '文件已失效或无法读取，请重新选择或粘贴 XML。', parent=self.root)
            return
        self.remember_pairing(path, self.saved_pairings.get(path, ''))

    def remember_pairing(self, path, name):
        self.saved_pairings[path] = name
        self.values['pairing_file'].set(path)
        try:
            self.save_settings()
        except OSError:
            self.append('已选用配对文件，但无法保存配对列表和选择。请检查设置目录权限。')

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
        ttk.Label(body, text='下次打开时会恢复上次选择，也可以在“选择 / 管理”中切换。').pack(anchor='w', pady=(4, 12))
        row = ttk.Frame(body)
        row.pack(fill='x', pady=(0, 10))
        ttk.Label(row, text='配对备注（可选）').pack(side='left', padx=(0, 8))
        self.pairing_name = tk.StringVar()
        ttk.Entry(row, textvariable=self.pairing_name, style='Advanced.TEntry').pack(side='left', fill='x', expand=True)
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
            name = self.pairing_name.get().strip()
            if len(name) > 40 or not name.isprintable():
                raise ValueError('配对备注请使用不超过 40 个字符的单行文字。')
            directory = self.values['work_dir'].get().strip()
            if not directory:
                raise ValueError('请在高级选项中填写“备份与结果目录”。')
            output = import_record_xml(self.pairing_editor.get('1.0', 'end-1c'), Path(directory) / 'pairing')
        except (OSError, ValueError, TypeError) as exc:
            self.pairing_error.set(str(exc))
            return
        self.append('已保存 XML 配对文件，可在“选择 / 管理”中再次选用。')
        self.remember_pairing(str(output), name)
        self.pairing_dialog.destroy()

    def current_connection_target(self):
        return tuple(self.values[key].get().strip() for key in ('pairing_file', 'device_ip', 'port'))

    def set_connection(self, connected, text=None):
        self.connection_light.itemconfigure(self.connection_dot, fill='#22c55e' if connected else '#ef4444')
        self.connection_status.set(text or ('连接正常' if connected else '未连接'))

    def connection_changed(self, *_):
        self.set_connection(False, '待检查')

    def select_ipa(self, key):
        if key == 'custom':
            self.source_details_visible.set(True)
            self.ui.update_source()
            self.browse('ipa', 'file')
            self.ipa_entry.focus_set()
        else:
            self.source_details_visible.set(False)
            self.values['ipa'].set(IPA_PRESETS[key][1])

    def ipa_changed(self, *_):
        source = self.values['ipa'].get().strip()
        key = next((key for key, preset in IPA_PRESETS.items() if source == preset[1]), 'custom')
        self.ipa_source.set(key)
        if key == 'custom' and source:
            self.source_details_visible.set(True)
        for name, button in self.ipa_buttons.items():
            button.state(['selected'] if name == key and source else ['!selected'])
        family = source_family(source)
        if family != self.selected_family:
            self.mode_changed()
        self.selected_family = family
        target = {'livecontainer': 'SideStore+LC', 'sidestore': 'SideStore', 'sidekite': 'SideKite'}.get(family, '应用')
        self.mode_buttons[0].configure(text='覆盖更新已有 ' + target)
        self.ui.update_source()

    def add_rows(self, form, rows, start_row=0):
        ttk = self.ttk
        for index, (label, key, browse) in enumerate(rows, start=start_row):
            ttk.Label(form, text=label).grid(row=index, column=0, sticky='w', padx=(0, 12), pady=4)
            entry = ttk.Entry(form, textvariable=self.values[key], show='•' if key == 'password' else '',
                              style='Advanced.TEntry')
            entry.grid(row=index, column=1, sticky='ew', pady=4)
            self.extra_entries.append(entry)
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

    def toggle_source_details(self):
        self.source_details_visible.set(not bool(self.source_details.winfo_manager()))
        self.ui.update_source()

    def toggle_advanced(self):
        if self.advanced.winfo_manager():
            self.hide_advanced()
        else:
            self.advanced.pack(fill='both', expand=True)
            self.advanced_dialog.deiconify()
            self.advanced_dialog.lift()

    def hide_advanced(self):
        self.advanced.pack_forget()
        self.advanced_dialog.withdraw()

    def browse(self, key, kind):
        from tkinter import filedialog
        if key == 'ipa':
            value = filedialog.askopenfilename(parent=self.root, title='导入 IPA',
                                              filetypes=[('IPA 安装包', '*.ipa'), ('所有文件', '*.*')])
        else:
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
        config['app_family'] = self.selected_family
        required = ['email', 'password', 'anisette_server'] if action == 'login' else ['pairing_file', 'device_ip']
        if action == 'install':
            required += ['ipa', 'email', 'password', 'work_dir']
        labels = {'pairing_file': 'Remote Pairing 文件', 'device_ip': '设备 Wi-Fi 地址',
                  'ipa': 'IPA 文件或下载地址', 'email': 'Apple ID', 'password': '账户密码',
                  'work_dir': '备份与结果目录', 'anisette_server': 'Anisette 服务地址'}
        missing = [key for key in required if not config[key]]
        if missing:
            messagebox.showerror('填写信息', '请填写或选择：' + '、'.join(labels[key] for key in missing) + '。', parent=self.root)
            entry = self.ui.entries.get(missing[0])
            if entry is not None:
                entry.focus_set()
            return
        if action == 'install':
            prompt = ('首次无线安装：设备必须已配对且允许开发者应用。\n软件会检查设备，已有目标应用时停止，请改选覆盖更新。'
                      if config['mode'] == 'first-install' else
                      '将自动读取原应用，使用所填账号签名并覆盖更新。\n请确认已导出重要应用数据；自动备份仅包含小型配置文件。')
            if not messagebox.askokcancel('确认无线安装', prompt):
                return
        config['action'] = action
        if action in ('login', 'install'):
            try:
                self.save_settings()
            except OSError:
                self.append('本次使用所填 Anisette 地址，但无法保存服务器偏好。')
        if action == 'inspect':
            config.pop('email', None)
            config.pop('password', None)
        command = worker_command()
        kwargs = {'start_new_session': True} if os.name != 'nt' else {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', **kwargs)
        self.process.stdin.write(json.dumps(config) + '\n')
        self.process.stdin.flush()
        self.active_action = action
        self.task_error = None
        if action == 'login':
            self.login_status.set('登录中…')
        else:
            self.connection_target = self.current_connection_target()
            self.set_connection(False, '检查中')
        self.ui.set_busy(True)
        self.status.set('正在登录 Apple ID…' if action == 'login' else '任务进行中…')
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
                    self.ui.set_busy(False)
                    if self.active_action == 'login':
                        if self.login_status.get() == '已取消':
                            continue
                        if value or self.login_status.get() != '登录成功':
                            self.login_status.set('登录失败')
                            self.status.set(self.task_error or 'Apple 登录未完成，请查看日志。')
                        continue
                    if value:
                        self.set_connection(False, '任务失败')
                        self.status.set(self.task_error or '任务未完成，请查看日志。如已开始安装，先检查设备版本。')
                    elif '已完成' not in self.status.get():
                        self.status.set('无线检查完成，请核对原应用和签名 Team。')
                    continue
                try:
                    event = json.loads(value)
                except ValueError:
                    self.append(value)
                    continue
                if event.get('event') == 'error':
                    message = event['text'].removeprefix('RuntimeError: ')
                    if self.active_action == 'login' or message.startswith('Apple '):
                        self.task_error = message
                    self.append(message)
                elif event.get('event') == 'authentication':
                    success = event.get('success') is True
                    text = '登录成功' if success else '登录失败'
                    self.login_status.set(text)
                    self.status.set('Apple ID ' + text)
                    if success:
                        self.append('Apple ID 登录成功，已通过账号认证与开发者会话检查。')
                elif event.get('event') == 'auth_challenge':
                    self.login_status.set('需要验证码')
                    self.status.set(event['text'])
                    self.append(event['text'])
                elif event.get('event') == 'auth_output':
                    self.append(event['text'])
                elif event.get('event') == 'stage':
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
                        self.append('未找到目标应用；设备已有有效配对文件时，可选择首次无线安装。')
                elif event.get('event') == 'identity':
                    self.values['bundle_id'].set(event['bundle_id'])
                    self.values['team_id'].set(event['team_id'])
                    self.append('安装目标：' + event['bundle_id'] + ' · Team ' + event['team_id'])
                elif event.get('event') == 'complete':
                    self.status.set('已完成无线安装：' + event['new_version'])
                    self.append('备份与回执：' + event['work_dir'])
                    self.append('请在设备上打开已安装的应用；使用 SideStore 时核对配对、登录原签名账号，并手动 Refresh 验证续签。')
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
            if self.active_action == 'login':
                self.login_status.set('已取消')
            else:
                self.set_connection(False, '已取消')
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(self.process.pid), '/T', '/F'], capture_output=True)
            else:
                os.killpg(self.process.pid, signal.SIGTERM)
            self.status.set('已取消 Apple 登录。' if self.active_action == 'login' else
                            '已请求取消；先检查设备版本，再决定是否重试。')

    def close(self):
        self.cancel()
        try:
            self.save_settings()
        except OSError:
            pass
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
        root = tk.Tk(className='LCWireless')
        if os.environ.get('LC_WIRELESS_SMOKE') == '1':
            from saved_credentials import CredentialStore
            backend = CredentialStore()._backend()
            if not all(callable(getattr(backend, name, None)) for name in
                       ('get_password', 'set_password', 'delete_password')):
                raise RuntimeError('Missing bundled credential store API')
            import plistlib
            import tempfile
            from wifi_connection import load_record
            with tempfile.TemporaryDirectory() as directory:
                app = App(root, settings_path=Path(directory) / 'ui-settings.json')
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
        else:
            app = App(root)
        root.mainloop()
