"""Compact desktop workspace: saved accounts, device connection and installation."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont
from ipa_sources import IPA_PRESETS


def rounded(canvas, width, height, radius, fill, outline):
    canvas.create_polygon(radius, 1, width-radius, 1, width-1, 1,
                          width-1, radius, width-1, height-radius, width-1, height-1,
                          width-radius, height-1, radius, height-1, 1, height-1,
                          1, height-radius, 1, radius, 1, 1,
                          smooth=True, fill=fill, outline=outline)


class Button(tk.Canvas):
    """Rounded button with the state API used by the desktop controller."""
    def __init__(self, parent, *, text, command, style='TButton', width=0):
        super().__init__(parent, highlightthickness=0, bd=0, takefocus=True)
        self._text, self._command, self._style, self._chars = text, command, style, width
        self._states, self._hover, self._size = set(), False, None
        self.bind('<Configure>', lambda _: self.redraw())
        self.bind('<Enter>', lambda _: self.hover(True))
        self.bind('<Leave>', lambda _: self.hover(False))
        self.bind('<Button-1>', lambda _: self.invoke())
        self.bind('<Return>', lambda _: self.invoke())
        self.bind('<space>', lambda _: self.invoke())
        self.bind('<FocusIn>', lambda _: self.redraw())
        self.bind('<FocusOut>', lambda _: self.redraw())
        self.redraw()

    def hover(self, active):
        self._hover = active
        self.redraw()

    def invoke(self):
        if 'disabled' not in self._states:
            return self._command()

    def state(self, states=None):
        if states is not None:
            for value in states:
                self._states.discard(value[1:]) if value.startswith('!') else self._states.add(value)
            self.redraw()
        return list(self._states)

    def instate(self, states):
        return all((value[1:] not in self._states) if value.startswith('!') else value in self._states for value in states)

    def configure(self, cnf=None, **kwargs):
        if cnf:
            kwargs.update(cnf)
        for key in ('text', 'style'):
            if key in kwargs:
                setattr(self, '_' + key, kwargs.pop(key))
        if 'state' in kwargs:
            self.state(['disabled'] if kwargs.pop('state') == 'disabled' else ['!disabled'])
        result = super().configure(**kwargs) if kwargs else None
        if hasattr(self, '_states'):
            self.redraw()
        return result

    config = configure

    def cget(self, key):
        if key in ('text', 'style'):
            return getattr(self, '_' + key)
        if key == 'state':
            return 'disabled' if 'disabled' in self._states else 'normal'
        return super().cget(key)

    def redraw(self):
        style = ttk.Style(self)
        states = list(self._states) + (['active'] if self._hover else [])
        font = tkfont.Font(self, font=style.lookup(self._style, 'font') or 'TkDefaultFont')
        padding = self.tk.splitlist(style.lookup(self._style, 'padding') or '10 6')
        px, py = int(padding[0]), int(padding[1] if len(padding)>1 else padding[0])
        lines = self._text.split('\n')
        size = (max(font.measure(line) for line in lines) + 2*px + 4,
                len(lines)*font.metrics('linespace') + 2*py + 4)
        if self._chars:
            size = (font.measure('0')*self._chars+2*px+4, size[1])
        if self._size != size:
            self._size = size
            super().configure(width=size[0], height=size[1])
        parent_style = self.master.cget('style') if isinstance(self.master, ttk.Frame) else 'TFrame'
        background = style.lookup(parent_style or 'TFrame', 'background')
        super().configure(background=background, cursor='arrow' if 'disabled' in self._states else 'hand2')
        width, height = self.winfo_width(), self.winfo_height()
        self.delete('all')
        fill = style.lookup(self._style, 'background', states)
        border = style.lookup(self._style, 'bordercolor', states)
        rounded(self, width, height, min(9,width/2,height/2), fill,
                '' if self._style == 'Link.TButton' else border)
        self.create_text(width/2, height/2, text=self._text, font=font,
                         fill=style.lookup(self._style,'foreground',states), justify='center')
        if self.focus_get() is self and 'disabled' not in self._states:
            self.create_rectangle(4,4,width-4,height-4,outline=style.lookup('Install.TButton','background'))


class Entry(tk.Canvas):
    def __init__(self, parent, *, variable, width=24, show='', state='normal'):
        font = tkfont.Font(parent, font='TkDefaultFont')
        super().__init__(parent, width=font.measure('0')*width+24,
                         height=font.metrics('linespace')+18, highlightthickness=0, bd=0)
        self.entry = ttk.Entry(self, textvariable=variable, width=width, show=show, state=state)
        self.window = self.create_window(10,6,window=self.entry,anchor='nw')
        self.bind('<Configure>',lambda _: self.redraw())

    def redraw(self):
        style = ttk.Style(self)
        parent_style = self.master.cget('style') if isinstance(self.master,ttk.Frame) else 'TFrame'
        self.configure(background=style.lookup(parent_style or 'TFrame','background'))
        width,height = self.winfo_width(), self.winfo_height()
        self.delete('border')
        polygon = self.create_polygon(10,1,width-10,1,width-1,1,width-1,10,width-1,height-10,
                                      width-1,height-1,width-10,height-1,10,height-1,1,height-1,1,height-10,
                                      1,10,1,1,smooth=True,fill=style.lookup('TEntry','fieldbackground'),
                                      outline=style.lookup('TButton','bordercolor'),tags='border')
        self.tag_lower(polygon)
        self.itemconfigure(self.window,width=max(1,width-20),height=max(1,height-12))


class Switch(tk.Canvas):
    def __init__(self, parent, variable, command):
        super().__init__(parent, width=122, height=30, highlightthickness=0, bd=0, takefocus=True)
        self.variable, self.command = variable, command
        self.bind('<Button-1>', lambda _: self.invoke())
        self.bind('<space>', lambda _: self.invoke())
        self.bind('<Return>', lambda _: self.invoke())
        self.variable.trace_add('write', lambda *_: self.redraw())

    def invoke(self):
        self.variable.set(not self.variable.get())
        self.command()

    def redraw(self):
        style = ttk.Style(self)
        self.configure(background=style.lookup('TFrame','background'), cursor='hand2')
        self.delete('all')
        self.create_text(0,15,text='夜间模式',anchor='w',font='TkDefaultFont',
                         fill=style.lookup('Muted.TLabel','foreground'))
        fill = style.lookup('Install.TButton','background') if self.variable.get() else style.lookup('TButton','background')
        self.create_polygon(92,4,109,4,120,4,120,15,120,26,109,26,92,26,81,26,81,15,81,4,
                            smooth=True,fill=fill,outline=style.lookup('TButton','bordercolor'))
        left = 99 if self.variable.get() else 84
        self.create_oval(left,7,left+16,23,fill='#ffffff',outline='')


class Panel(tk.Canvas):
    def __init__(self, parent, *, stretch=False):
        super().__init__(parent, highlightthickness=0, bd=0, width=300, height=100)
        self.stretch = stretch
        self.surface, self.border = '#ffffff', '#d9dfe9'
        self.content = ttk.Frame(self, style='Card.TFrame')
        self.window = self.create_window(16, 16, window=self.content, anchor='nw')
        self.bind('<Configure>', self.resize)
        self.content.bind('<Configure>', self.request_height)

    def request_height(self, _=None):
        if not self.stretch:
            height = self.content.winfo_reqheight() + 32
            if self.winfo_reqheight() != height:
                self.configure(height=height)

    def resize(self, _=None):
        width, height = self.winfo_width(), self.winfo_height()
        self.itemconfigure(self.window, width=max(1, width - 32),
                           height=max(1, height - 32) if self.stretch else 0)
        self.delete('surface')
        radius = min(12, width / 2, height / 2)
        self.create_polygon(
            1 + radius, 1, width - radius - 1, 1, width - 1, 1,
            width - 1, 1 + radius, width - 1, height - radius - 1,
            width - 1, height - 1, width - radius - 1, height - 1,
            1 + radius, height - 1, 1, height - 1, 1, height - radius - 1,
            1, 1 + radius, 1, 1,
            smooth=True, fill=self.surface, outline=self.border, tags='surface')
        self.tag_lower('surface')

    def theme(self, background, surface, border):
        self.surface, self.border = surface, border
        self.configure(background=background)
        self.resize()


class DesktopUI:
    def __init__(self, app, resource_root):
        self.app, self.root, self.panels = app, app.root, []
        self.buttons, self.entry_frames = [], []
        self.sidebar_width = 272
        self.outer = ttk.Frame(self.root)
        self.outer.pack(fill='both', expand=True)
        self.workspace = ttk.Frame(self.outer)
        self.workspace.place(relx=.5, y=16, anchor='n', width=1168, height=808)
        self.outer.bind('<Configure>', self.resize_workspace)
        header = ttk.Frame(self.workspace)
        self.header = header
        header.pack(fill='x', pady=(0, 16))
        self.icon_photo = tk.PhotoImage(file=str(resource_root / 'assets/icons/lc-wireless-256.png'))
        self.header_photo = tk.PhotoImage(file=str(resource_root / 'assets/icons/lc-wireless-48.png'))
        self.root.iconphoto(True, self.icon_photo)
        ttk.Label(header, image=self.header_photo).pack(side='left', padx=(0, 12))
        title = ttk.Frame(header)
        title.pack(side='left')
        ttk.Label(title, text='LC Wireless', font=('', 23, 'bold')).pack(anchor='w')
        ttk.Label(title, text='无线安装助手', style='Muted.TLabel').pack(anchor='w')
        app.night_button = Switch(header, app.night_mode, app.toggle_night_mode)
        app.night_button.pack(side='right')
        columns = ttk.Frame(self.workspace)
        columns.pack(fill='both', expand=True)
        columns.columnconfigure(0, minsize=self.sidebar_width)
        columns.columnconfigure(1, weight=1)
        columns.rowconfigure(0, weight=1)
        sidebar = ttk.Frame(columns, width=self.sidebar_width)
        sidebar.grid(row=0, column=0, sticky='nsew')
        sidebar.pack_propagate(False)
        self.main = ttk.Frame(columns)
        self.main.grid(row=0, column=1, sticky='nsew', padx=(20, 0))
        self.main.columnconfigure(0, weight=1)
        self.main.rowconfigure(2, weight=1)
        self.entries = {}
        self.account_panel(sidebar)
        self.management_panel(sidebar)
        self.device_panel()
        self.install_panel()
        self.log_panel()
        self.advanced_window()
        self.refresh_accounts(app.values['email'].get())
        self.set_busy(False)

    def panel(self, parent, *, stretch=False):
        panel = Panel(parent, stretch=stretch)
        self.panels.append(panel)
        return panel

    def label(self, parent, text='', *, muted=False, heading=False, **kwargs):
        style = 'Heading.Card.TLabel' if heading else 'Muted.Card.TLabel' if muted else 'Card.TLabel'
        return ttk.Label(parent, text=text, style=style, **kwargs)

    def button(self, parent, **kwargs):
        button = Button(parent, **kwargs)
        self.buttons.append(button)
        return button

    def entry(self, parent, **kwargs):
        frame = Entry(parent, **kwargs)
        self.entry_frames.append(frame)
        return frame

    def account_panel(self, parent):
        def select_all(event):
            # Tk maps Ctrl+A to the start of the line on X11 and macOS.
            event.widget.selection_range(0, 'end')
            event.widget.icursor('end')
            return 'break'

        app = self.app
        panel = self.panel(parent)
        panel.pack(fill='x')
        frame = panel.content
        heading = ttk.Frame(frame, style='Card.TFrame')
        heading.pack(fill='x', pady=(0, 12))
        self.label(heading, 'Apple ID', heading=True).pack(side='left')
        self.label(heading, textvariable=app.login_status, muted=True).pack(side='right')
        self.label(frame, '已保存的账号', muted=True).pack(anchor='w', pady=(0, 6))
        accounts = ttk.Frame(frame, style='Card.TFrame')
        accounts.pack(fill='x')
        scrollbar = ttk.Scrollbar(accounts)
        scrollbar.pack(side='right', fill='y')
        self.account_list = tk.Listbox(accounts, height=3, exportselection=False,
                                       highlightthickness=1, relief='flat', bd=0,
                                       yscrollcommand=scrollbar.set)
        self.account_list.pack(fill='x')
        scrollbar.configure(command=self.account_list.yview)
        self.account_list.bind('<<ListboxSelect>>', self.account_selected)
        self.account_list.bind('<Double-Button-1>', lambda _: app.login())
        buttons = ttk.Frame(frame, style='Card.TFrame')
        buttons.pack(fill='x', pady=(8, 12))
        self.use_account_button = self.button(buttons, text='登录', style='Install.TButton',
                                             command=app.login, width=0)
        self.use_account_button.pack(side='left', fill='x', expand=True, padx=(0, 8))
        self.delete_account_button = self.button(buttons, text='删除', style='Danger.TButton',
                                                command=app.delete_account, width=6)
        self.delete_account_button.pack(side='right')
        ttk.Separator(frame).pack(fill='x', pady=(0, 12))
        for label, key in [('Apple ID', 'email'), ('账户密码', 'password')]:
            heading = ttk.Frame(frame, style='Card.TFrame')
            heading.pack(fill='x', pady=(0, 5))
            self.label(heading, label, muted=True).pack(side='left')
            if key == 'password':
                self.show_password = tk.BooleanVar(value=False)
                self.show_password_button = ttk.Checkbutton(
                    heading, text='显示密码', style='Card.TCheckbutton', variable=self.show_password,
                    command=lambda: self.entries['password'].configure(show='' if self.show_password.get() else '•'))
                self.show_password_button.pack(side='right')
            entry = self.entry(frame, variable=app.values[key], width=24,
                               show='•' if key == 'password' else '')
            entry.entry.bind('<Control-a>', select_all)
            entry.entry.bind('<Control-Lock-A>', select_all)
            if key == 'password':
                # Replacing an existing password should not copy it to X11 PRIMARY.
                entry.entry.configure(exportselection=False)
                entry.entry.bind('<FocusIn>', select_all)
            entry.pack(fill='x', pady=(0, 12))
            self.entries[key] = entry.entry
        self.save_account_button = self.button(frame, text='保存账号与密码', command=app.save_account)
        self.save_account_button.pack(fill='x')

    def management_panel(self, parent):
        panel = self.panel(parent)
        panel.pack(fill='x', pady=(16, 0))
        self.label(panel.content, '管理', heading=True).pack(anchor='w', pady=(0, 10))
        self.manage_pairing_button = self.button(panel.content, text='配对文件管理', command=self.open_pairing_menu)
        self.manage_pairing_button.pack(fill='x', pady=(0, 8))
        self.advanced_button = self.button(panel.content, text='高级选项', command=self.app.toggle_advanced)
        self.advanced_button.pack(fill='x')

    def device_panel(self):
        app = self.app
        panel = self.panel(self.main)
        panel.grid(row=0, column=0, sticky='ew')
        frame = panel.content
        header = ttk.Frame(frame, style='Card.TFrame')
        header.pack(fill='x', pady=(0, 12))
        self.label(header, '设备连接', heading=True).pack(side='left')
        connection = ttk.Frame(header, style='Card.TFrame')
        connection.pack(side='right')
        app.connection_light = tk.Canvas(connection, width=16, height=16, highlightthickness=0)
        app.connection_light.pack(side='left')
        app.connection_dot = app.connection_light.create_oval(4, 4, 12, 12, fill='#ef4444', outline='')
        app.connection_status = tk.StringVar(value='未检查')
        self.label(connection, textvariable=app.connection_status, muted=True).pack(side='left', padx=(4, 0))
        fields = ttk.Frame(frame, style='Card.TFrame')
        fields.pack(fill='x')
        fields.columnconfigure(2, weight=1)
        self.label(fields, 'Remote Pairing 文件', muted=True).grid(row=0, column=0, sticky='w', pady=(0, 5))
        self.label(fields, '设备 Wi-Fi 地址', muted=True).grid(row=0, column=1, sticky='w', padx=(16, 0), pady=(0, 5))
        pairing = ttk.Frame(fields, style='Card.TFrame')
        pairing.grid(row=1, column=0, sticky='w')
        app.pairing_display = tk.StringVar()
        pairing_field = self.entry(pairing, variable=app.pairing_display, state='readonly', width=20)
        pairing_field.pack(side='left')
        self.pairing_entry = pairing_field.entry
        app.pairing_menu = tk.Menu(self.root, tearoff=False, postcommand=self.refresh_saved_pairings)
        for label, command in [('选择配对文件…', lambda: app.browse('pairing_file', 'file')),
                               ('粘贴 XML…', app.paste_pairing_xml),
                               ('导出 XML…', app.export_pairing_xml), ('复制 XML', app.copy_pairing_xml)]:
            app.pairing_menu.add_command(label=label, command=command)
        app.pairing_menu.add_separator()
        app.pairing_menu.add_command(label='已保存的 XML', state='disabled')
        self.pairing_heading = app.pairing_menu.index('end')
        app.pairing_button = self.button(pairing, text='选择 / 管理 ▾', command=self.open_device_pairing_menu)
        app.pairing_button.pack(side='right', padx=(8, 0))
        app.values['pairing_file'].trace_add('write', self.pairing_changed)
        self.pairing_changed()
        device_field = self.entry(fields, variable=app.values['device_ip'], width=20)
        device_field.grid(row=1, column=1, sticky='w', padx=(16, 0))
        self.device_entry = device_field.entry
        fields.bind('<Configure>', lambda event: pairing_field.configure(
            width=max(150, min(460, event.width-device_field.winfo_reqwidth()
                               -app.pairing_button.winfo_reqwidth()-24))))
        self.entries['device_ip'] = self.device_entry
        app.inspect_button = self.button(frame, text='检查无线连接', command=lambda: app.start('inspect'))
        app.inspect_button.pack(anchor='w', pady=(10, 0))

    def pairing_changed(self, *_):
        value = self.app.values['pairing_file'].get().strip()
        name = self.app.saved_pairings.get(value) or Path(value).name
        self.app.pairing_display.set(name if value else '选择本设备配对文件')

    def refresh_saved_pairings(self):
        app = self.app
        menu = app.pairing_menu
        menu.delete(self.pairing_heading + 1, 'end')
        choices = app.pairing_choices()
        menu.entryconfigure(self.pairing_heading, label='已保存的 XML' if choices else '暂无已保存的 XML')
        current = app.values['pairing_file'].get()
        for path, name in choices.items():
            filename = Path(path).name
            label = f'{name}（{filename}）' if name else filename
            menu.add_command(label=label, accelerator='当前使用' if path == current else '',
                             command=lambda p=path: app.use_saved_pairing(p))

    def open_pairing_menu(self):
        self.show_pairing_menu(self.manage_pairing_button)

    def open_device_pairing_menu(self):
        self.show_pairing_menu(self.app.pairing_button)

    def show_pairing_menu(self, button):
        menu = self.app.pairing_menu
        if menu.winfo_ismapped():
            self.close_pairing_menu()
            return
        menu.bind('<Escape>', lambda _: self.close_pairing_menu() or 'break')
        menu.tk_popup(button.winfo_rootx(), button.winfo_rooty()+button.winfo_height())

    def close_pairing_menu(self):
        try:
            self.root.tk.call('tk::MenuUnpost', self.app.pairing_menu)
        except tk.TclError:
            self.app.pairing_menu.unpost()
            self.app.pairing_menu.grab_release()

    def install_panel(self):
        app = self.app
        panel = self.panel(self.main)
        panel.grid(row=1, column=0, sticky='ew', pady=16)
        frame = panel.content
        self.label(frame, '安装应用', heading=True).pack(anchor='w', pady=(0, 12))
        choices = ttk.Frame(frame, style='Card.TFrame')
        choices.pack(fill='x')
        for column in range(3):
            choices.columnconfigure(column, weight=1, uniform='ipa')
        positions = {'sidestore-stable': (0, 0), 'sidestore-nightly': (1, 0),
                     'lc-stable': (0, 1), 'lc-nightly': (1, 1),
                     'sidekite-stable': (0, 2), 'custom': (1, 2)}
        app.ipa_buttons = {}
        for key, (row, column) in positions.items():
            text = IPA_PRESETS[key][0] if key != 'custom' else '导入 IPA'
            button = self.button(choices, text=text, style='IPA.TButton', width=0,
                                command=lambda key=key: app.select_ipa(key))
            button.grid(row=row, column=column, sticky='nsew',
                        padx=(0, 8 if column < 2 else 0), pady=(0, 8 if row == 0 else 0))
            app.ipa_buttons[key] = button
        source = ttk.Frame(frame, style='Card.TFrame')
        source.pack(fill='x', pady=(10, 0))
        source.columnconfigure(0, weight=1)
        self.source_hint = tk.StringVar()
        self.source_label = self.label(source, textvariable=self.source_hint, muted=True, wraplength=470)
        self.source_label.grid(row=0, column=0, sticky='w')
        app.source_toggle_button = self.button(source, text='查看来源', style='Link.TButton',
                                              command=app.toggle_source_details)
        app.source_toggle_button.grid(row=0, column=1, sticky='e', padx=(8, 0))
        app.source_details = ttk.Frame(frame, style='Card.TFrame')
        self.label(app.source_details, 'IPA 路径 / 下载地址', muted=True).pack(anchor='w', pady=(0, 5))
        entry_row = ttk.Frame(app.source_details, style='Card.TFrame')
        entry_row.pack(fill='x')
        ipa_field = self.entry(entry_row, variable=app.values['ipa'], width=48)
        ipa_field.pack(side='left')
        app.ipa_entry = ipa_field.entry
        app.ipa_browse_button = self.button(entry_row, text='选择文件…', command=lambda: app.browse('ipa', 'file'))
        app.ipa_browse_button.pack(side='left', padx=(8, 0))
        self.mode_row = ttk.Frame(frame, style='Card.TFrame')
        self.mode_row.pack(fill='x', pady=(12, 10))
        app.mode_buttons = [ttk.Radiobutton(self.mode_row, text=label, variable=app.values['mode'],
                                           value=mode, command=app.mode_changed, style='Card.TRadiobutton')
                             for label, mode in [('覆盖更新已有 SideStore+LC', 'upgrade'),
                                                 ('首次无线安装（已有配对）', 'first-install')]]
        for button in app.mode_buttons:
            button.pack(side='left', padx=(0, 16))
        actions = ttk.Frame(frame, style='Card.TFrame')
        actions.pack(fill='x')
        app.install_button = self.button(actions, text='签名并无线安装', style='Install.TButton',
                                        command=lambda: app.start('install'))
        app.install_button.pack(side='left', fill='x', expand=True)
        app.cancel_button = self.button(actions, text='取消任务', command=app.cancel)
        app.cancel_button.pack(side='right', padx=(10, 0))

    def update_source(self):
        app = self.app
        key, source = app.ipa_source.get(), app.values['ipa'].get().strip()
        hint = ('SideKite：安装时自动解析官方最新版 IPA 下载地址。' if key == 'sidekite-stable'
                else '安装时自动下载官方 IPA。' if key != 'custom'
                else '自定义 IPA：使用本地文件或 IPA 下载直链。' if source else '')
        self.source_hint.set(hint)
        visible = app.source_details_visible.get()
        if visible:
            app.source_details.pack(fill='x', before=self.mode_row, pady=(10, 0))
        else:
            app.source_details.pack_forget()
        app.source_toggle_button.configure(text='收起来源' if visible else '查看来源')
        self.root.after_idle(self.ensure_height)

    def ensure_height(self):
        if len(self.panels) < 5:
            return
        minimum = max(800, self.panels[2].winfo_reqheight() + self.panels[3].winfo_reqheight()
                      + self.panels[4].content.winfo_reqheight() + self.header.winfo_reqheight() + 116)
        width, height = self.root.minsize()
        if height != minimum:
            self.root.minsize(width, minimum)

    def log_panel(self):
        app = self.app
        panel = self.panel(self.main, stretch=True)
        panel.grid(row=2, column=0, sticky='nsew')
        frame = panel.content
        heading = ttk.Frame(frame, style='Card.TFrame')
        heading.pack(fill='x', pady=(0, 8))
        self.label(heading, '任务日志', heading=True).pack(side='left')
        app.status = tk.StringVar(value='未开始')
        self.status_label = self.label(heading, textvariable=app.status, muted=True, wraplength=440)
        self.status_label.pack(side='right', padx=(12, 0))
        otp_row = ttk.Frame(frame, style='Card.TFrame')
        otp_row.pack(side='bottom', fill='x', pady=(10, 0))
        self.label(otp_row, '验证码 / 认证输入', muted=True).pack(side='left')
        app.otp = tk.StringVar()
        otp_field = self.entry(otp_row, variable=app.otp, width=18)
        otp_field.pack(side='left', padx=(12, 8))
        self.otp_entry = otp_field.entry
        self.send_button = self.button(otp_row, text='发送', command=app.send_otp, width=6)
        self.send_button.pack(side='left')
        viewport = ttk.Frame(frame, style='Card.TFrame')
        viewport.pack(fill='both', expand=True)
        scrollbar = ttk.Scrollbar(viewport)
        scrollbar.pack(side='right', fill='y')
        app.log = tk.Text(viewport, height=2, wrap='word', state='disabled', bd=0,
                          font='TkDefaultFont', yscrollcommand=scrollbar.set)
        app.log.pack(fill='both', expand=True)
        scrollbar.configure(command=app.log.yview)

    def advanced_window(self):
        app = self.app
        app.advanced_dialog = tk.Toplevel(self.root)
        app.advanced_dialog.title('高级选项')
        app.advanced_dialog.geometry('680x340')
        app.advanced_dialog.minsize(640, 320)
        app.advanced_dialog.transient(self.root)
        app.advanced_dialog.withdraw()
        app.advanced_dialog.protocol('WM_DELETE_WINDOW', app.hide_advanced)
        app.advanced = ttk.Frame(app.advanced_dialog, padding=16)
        app.advanced.columnconfigure(1, weight=1)
        app.add_rows(app.advanced, [('应用 Bundle ID（通常自动）', 'bundle_id', None),
                                    ('签名 Team ID（通常自动）', 'team_id', None),
                                    ('配对端口（0 = 自动）', 'port', None),
                                    ('电脑 Anisette 服务器', 'anisette_server', None),
                                    ('备份与结果目录', 'work_dir', 'dir')])
        ttk.Button(app.advanced, text='完成', command=app.hide_advanced).grid(row=5, column=1, sticky='e', pady=(12, 0))

    def resize_workspace(self, event):
        width, height = max(1, event.width - 32), max(1, event.height - 32)
        self.workspace.place_configure(width=width, height=height)
        wrap = max(240, width - self.sidebar_width - 170)
        self.source_label.configure(wraplength=wrap)
        self.status_label.configure(wraplength=max(160, wrap - 90))

    def selected_account(self):
        selected = self.account_list.curselection()
        ids = self.app.saved_apple_ids
        return ids[selected[0]] if selected and selected[0] < len(ids) else None

    def account_buttons(self):
        idle = not self.app.task_running()
        self.use_account_button.configure(state='normal' if idle else 'disabled')
        self.delete_account_button.configure(state='normal' if idle and self.selected_account() is not None else 'disabled')

    def account_selected(self, _):
        if self.selected_account() is not None and not self.app.task_running():
            self.app.use_account()
        self.account_buttons()

    def refresh_accounts(self, preferred=''):
        self.account_list.configure(state='normal')
        self.account_list.delete(0, 'end')
        ids = self.app.saved_apple_ids
        for email in ids:
            self.account_list.insert('end', email)
        if not ids:
            self.account_list.insert('end', '暂无已保存账号')
        else:
            index = next((i for i, email in enumerate(ids) if email.casefold() == preferred.casefold()), 0)
            self.account_list.selection_set(index)
            self.account_list.see(index)
        self.account_buttons()

    def set_busy(self, busy):
        app = self.app
        controls = [app.inspect_button, app.install_button, *app.mode_buttons, *app.ipa_buttons.values(),
                    app.ipa_entry, app.ipa_browse_button, app.source_toggle_button, app.pairing_button,
                    self.manage_pairing_button, self.advanced_button, self.save_account_button,
                    self.show_password_button,
                    *self.entries.values(), *app.extra_entries]
        for widget in controls:
            widget.configure(state='disabled' if busy else 'normal')
        self.pairing_entry.configure(state='disabled' if busy else 'readonly')
        self.account_list.configure(state='disabled' if busy else 'normal')
        for widget in (app.cancel_button, self.otp_entry, self.send_button):
            widget.configure(state='normal' if busy else 'disabled')
        for index in range(app.pairing_menu.index('end') + 1):
            if index != self.pairing_heading and app.pairing_menu.type(index) == 'command':
                app.pairing_menu.entryconfigure(index, state='disabled' if busy else 'normal')
        self.account_buttons()

    def apply_theme(self):
        app, style = self.app, self.app.style
        dark = app.night_mode.get()
        bg, fg = ('#111214', '#f3f4f6') if dark else ('#f2f4f8', '#202b3d')
        card, field = ('#24262b', '#1b1d21') if dark else ('#ffffff', '#f7f8fb')
        border, muted = ('#3b3e46', '#9ba1ad') if dark else ('#d9dfe9', '#68758b')
        button, active = ('#30333a', '#3c4250') if dark else ('#f1f4f9', '#e3e9f2')
        accent, selected = ('#2584ff', '#17385f') if dark else ('#2563eb', '#eaf2ff')
        self.root.configure(background=bg)
        app.advanced_dialog.configure(background=bg)
        style.configure('.', background=bg, foreground=fg, fieldbackground=field,
                        bordercolor=border, lightcolor=border, darkcolor=border,
                        selectbackground=accent, selectforeground='#ffffff')
        style.configure('Muted.TLabel', foreground=muted)
        style.configure('Card.TFrame', background=card)
        style.configure('Card.TLabel', background=card)
        style.configure('Muted.Card.TLabel', background=card, foreground=muted)
        style.configure('Heading.Card.TLabel', background=card, font=('', 16, 'bold'))
        style.configure('TButton', background=button, padding=(10, 6))
        style.map('TButton', background=[('disabled', card), ('pressed', active), ('active', active)],
                  foreground=[('disabled', muted)])
        style.configure('TMenubutton', background=button, padding=(8, 6), arrowcolor=fg)
        style.map('TMenubutton', background=[('disabled', card), ('active', active)],
                  foreground=[('disabled', muted)])
        style.configure('Install.TButton', background=accent, foreground='#ffffff', font=app.action_font,
                        padding=(12, 7), bordercolor=accent, lightcolor=accent, darkcolor=accent)
        style.map('Install.TButton', background=[('disabled', button), ('pressed', '#1d4ed8'), ('active', '#2563eb')],
                  foreground=[('disabled', muted), ('!disabled', '#ffffff')],
                  bordercolor=[('disabled', border), ('!disabled', accent)])
        style.configure('Danger.TButton', foreground='#ef666d' if dark else '#b91c1c')
        style.configure('Link.TButton', background=card, foreground=accent, padding=(2, 2), borderwidth=0)
        style.map('Link.TButton', background=[('active', card), ('!active', card)])
        style.configure('IPA.TButton', font=app.ipa_font, padding=(8, 6), anchor='center')
        style.map('IPA.TButton', background=[('disabled', card), ('selected', selected), ('active', active)],
                  foreground=[('disabled', muted), ('selected', '#ffffff' if dark else accent)],
                  bordercolor=[('selected', accent)], lightcolor=[('selected', accent)], darkcolor=[('selected', accent)])
        style.configure('TEntry', insertcolor=fg, padding=0, borderwidth=0, relief='flat',
                        bordercolor=field, lightcolor=field, darkcolor=field)
        style.configure('Advanced.TEntry', padding=6, borderwidth=1)
        style.map('TEntry', fieldbackground=[('disabled', card), ('readonly', field)],
                  foreground=[('disabled', muted)])
        style.configure('Card.TRadiobutton', background=card, indicatorbackground=field, indicatorforeground=fg)
        style.map('Card.TRadiobutton', background=[('active', card)], foreground=[('disabled', muted)])
        style.configure('Card.TCheckbutton', background=card, indicatorbackground=field, indicatorforeground=fg)
        style.map('Card.TCheckbutton', background=[('active', card)], foreground=[('disabled', muted)])
        app.log.configure(background=field, foreground=fg, insertbackground=fg,
                          selectbackground=accent, selectforeground='#ffffff',
                          highlightbackground=border, highlightcolor=border, relief='flat', highlightthickness=1)
        self.account_list.configure(background=field, foreground=fg, selectbackground=accent,
                                    selectforeground='#ffffff', highlightbackground=border, highlightcolor=accent)
        if not app.saved_apple_ids:
            self.account_list.itemconfigure(0, foreground=muted)
        app.connection_light.configure(background=card)
        app.pairing_menu.configure(background=button, foreground=fg, activebackground=active,
                                   activeforeground=fg, disabledforeground=muted)
        for panel in self.panels:
            panel.theme(bg, card, border)
        for button in self.buttons:
            button.redraw()
        for frame in self.entry_frames:
            frame.redraw()
        app.night_button.redraw()
        if app.pairing_dialog is not None and app.pairing_dialog.winfo_exists():
            app.pairing_dialog.configure(background=bg)
            app.pairing_editor.configure(background=field, foreground=fg, insertbackground=fg,
                                         selectbackground=accent, selectforeground='#ffffff',
                                         highlightbackground=border, highlightcolor=border)
