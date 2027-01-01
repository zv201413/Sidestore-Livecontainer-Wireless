LC Wireless v1.2.0 采用分栏界面与统一应用图标，支持保存 Apple ID 与密码，自动下载 SideKite 最新正式版。四个平台同时提供安装版与便携 ZIP，均内置签名工具和运行依赖。

### 本次更新

- 优先保留助手的 Anisette 地址；首次启动读取本机 iLoader 的自定义服务器配置，无有效配置时使用默认服务。自定义服务器采用其返回的客户端信息，可复用本机认证兼容服务，登录、安装和退出时保存地址。
- 修正 GrandSlam 登录请求的应用身份：初始请求与密码证明请求使用 LC Wireless 的名称、Bundle ID 和 `capp`，并保持重新同步后的认证数据一致；针对初始请求返回 `-20970` 的兼容问题增加明确提示。参考 [isideload PR #41](https://github.com/nab138/isideload/pull/41)，真实账号登录仍需在用户电脑上验证。
- “登录”改为立即验证 Apple ID 与开发者会话，显示成功、失败或需要验证码；登录无需 IPA、配对或设备地址，底部输入框支持登录双重验证。
- 修复检查无线连接后密码被清空导致安装缺项的问题；缺项弹窗明确显示字段名称，官方 IPA 预设不要求手动选文件。
- 修复最大化时内容区固定宽度造成的两侧大面积留白，内容区随窗口展开，输入框仍限制合理宽度。
- 增加“显示密码”选项，默认隐藏，勾选后显示当前输入，取消后恢复隐藏。
- 修复配对文件菜单展开后无法正常收起的问题，支持点击外部、Esc 和再次点击入口关闭。
- 选择 LiveContainer＋SideStore 稳定版或 Nightly 时，覆盖更新选项统一显示“覆盖更新已有 SideStore+LC”，避免与单独 SideStore 混淆。
- 左侧集中显示账号与管理入口，右侧显示设备连接、安装应用和日志；输入框限制宽度，移除重复的常驻操作提示，官方下载来源默认折叠。
- 支持保存、选择和删除账号与密码，密码使用系统凭据存储；选择账号载入凭据，保存与载入不代表认证成功，签名安装可能再次要求认证。
- 使用统一蓝色无线设备图标，接入窗口、Windows 程序与安装包、macOS 应用包和 Linux 应用菜单。
- IPA 版本按钮采用较小的常规字体与紧凑边距，统一为两行文字，按文字长度分配宽度；在最小窗口下完整显示六个入口。
- 增加 SideKite（最新版）入口，每次安装时查询官方最新正式发布的 IPA 附件，不固定版本号或文件名，实际版本与附件名称显示在日志中。
- 支持识别、检查、首次签名安装与覆盖更新 SideKite；切换 LC、SideStore 与 SideKite 时清空旧目标身份。
- 最新发布查询失败、缺少 IPA 或存在多个 IPA 无法自动确定时，停止并提示重试或手动输入官方 IPA 直链，避免回退到旧版本。
- 增加 Windows 安装向导（快捷方式与卸载）、Linux .deb（应用菜单与系统包管理）和 macOS DMG（拖入“应用程序”安装）。安装版直接复用同一云端构建的便携客户端，保留原有 ZIP 及校验文件，并提供独立安装版校验清单。

保留 SideStore 与 LiveContainer＋SideStore 的稳定版／Nightly 入口、本地 IPA 导入、夜间模式、XML 配对管理与无线连接信号灯。四个平台由同一版本源码构建，附件在云端校验后直接上传 Release。

### 安装版下载

| 平台 | 安装包 | 校验清单 |
| --- | --- | --- |
| Windows x86_64 | [Setup.exe](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/LCWireless-windows-x86_64-setup.exe) | [SHA256SUMS-installers-windows-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/SHA256SUMS-installers-windows-x86_64.txt) |
| macOS Apple Silicon | [ARM DMG](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/LCWireless-macos-arm64.dmg) | [SHA256SUMS-installers-macos-arm64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/SHA256SUMS-installers-macos-arm64.txt) |
| macOS Intel | [Intel DMG](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/LCWireless-macos-x86_64.dmg) | [SHA256SUMS-installers-macos-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/SHA256SUMS-installers-macos-x86_64.txt) |
| Ubuntu 24.04+／兼容 Debian x86_64 | [.deb](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/LCWireless-linux-x86_64.deb) | [SHA256SUMS-installers-linux-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/SHA256SUMS-installers-linux-x86_64.txt) |

安装与卸载步骤见 [电脑助手说明](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/blob/main/docs/02-desktop.md)。Linux 安装包要求 glibc 2.39 或以上。

### 便携版下载

| 平台 | 完整客户端（内置签名工具） | 校验清单 |
| --- | --- | --- |
| Windows x86_64 | [LCWireless-windows-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/LCWireless-windows-x86_64.zip) | [SHA256SUMS-windows-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/SHA256SUMS-windows-x86_64.txt) |
| macOS Apple Silicon（M 系列） | [LCWireless-macos-arm64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/LCWireless-macos-arm64.zip) | [SHA256SUMS-macos-arm64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/SHA256SUMS-macos-arm64.txt) |
| macOS Intel | [LCWireless-macos-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/LCWireless-macos-x86_64.zip) | [SHA256SUMS-macos-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/SHA256SUMS-macos-x86_64.txt) |
| Linux x86_64 | [LCWireless-linux-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/LCWireless-linux-x86_64.zip) | [SHA256SUMS-linux-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.2.0/SHA256SUMS-linux-x86_64.txt) |

---

LC Wireless 将设备检查、电脑签名、Remote Pairing 无线连接、安装和结果核验合并到一个桌面窗口，可直接输入 Apple 双重验证码。选择 IPA 和配对文件，填写设备地址及账号，即可一键执行；应用标识、团队和端口通常自动处理。

按自己的系统下载 Linux x86_64、Windows x86_64、macOS Apple Silicon 或 Intel 完整软件包，四个平台统一使用 ZIP，右键解压后即可打开，使用对应 SHA256SUMS 文件校验。Linux 运行 `LCWireless/LCWireless`，Windows 双击 `LCWireless.exe`，macOS 打开 `LCWireless.app`。

四个平台使用同一版本源码。发布页保留 4 个便携 ZIP 和 4 个原校验清单，另提供 4 个安装包和 4 个安装版校验清单，共 16 个附件。各平台执行源码测试、GUI 检查、签名工具编译和完整客户端打包启动检查；安装版另检查安装位置中的客户端启动，Windows／Linux 同时检查卸载，macOS 检查镜像及应用复制后的启动。

二进制与桌面软件均由 GitHub Actions 在对应系统上编译打包。签名工具基于 isideload，保留完整源码、MIT 许可证与上游修改补丁。软件支持覆盖更新及已有有效 Remote Pairing 时的首次无线安装，配对准备见仓库教程。macOS 包未经 Developer ID 公证。

`main` 构建成功后的附件由云端发布工作流直接校验并传送到最新 Release，无需本地中转。

自动备份只包含小型配置文件，请先导出重要容器数据。安装后在设备上核对版本、配对与续签结果。

本次发布为正式版。构建与界面检查的验证范围不包含真实设备签名、首次无线安装、覆盖更新和设备端续签；这些流程仍需在自己的设备上核对结果。
