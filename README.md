# SideStore / LiveContainer 安装与续签

本项目提供两个入口：**无线安装工具与教程**，以及 **LiveContainer 的三种安装与续签方案**。

| 入口 | 内容 | 开始阅读 |
| --- | --- | --- |
| **一：无线安装** | 原 Sidestore-Livecontainer-Wireless 项目：电脑助手一键签名＋Wi-Fi 安装，以及官方设备端安装路线 | [无线安装指南](docs/12-wireless-install.md) |
| **二：LiveContainer 的三种安装方案** | 官方 LC＋SideStore、Ultimate 三合一、SideKite＋LC 的下载、设置和续签 | [三种方案指南](docs/09-install-and-renewal-options.md) |

## 入口一：无线安装

**LC Wireless 电脑助手**把设备检查、电脑签名、无线连接、安装和结果核验放在一个窗口，支持已有配对文件后的首次安装与覆盖更新。

支持 SideStore、LiveContainer＋SideStore 的稳定版／Nightly 版，以及 SideKite 最新正式版，安装时自动查询并下载官方 IPA。版本按钮采用紧凑的两行文字布局；也可导入本地 IPA，或手动输入文件路径和下载直链。支持夜间模式、无线连接信号灯，以及 Remote Pairing XML 的粘贴导入、导出与复制。配对操作统一放在文件右侧的“选择 / 管理”菜单，安装入口使用醒目的蓝色按钮，操作见[软件说明](docs/02-desktop.md)。

界面采用左右分栏：左侧保存、选择和删除 Apple ID 与密码，右侧集中显示设备连接、应用版本和安装操作。密码使用系统凭据存储；选择账号载入凭据，点击“登录”即验证 Apple ID 并显示成功、失败或需要验证码。登录不要求 IPA、配对文件或设备地址；签名时可能再次要求认证。官方下载来源默认折叠，可按需查看或修改。程序和安装版使用统一的无线设备图标。

v1.3.0 更新登录认证请求与错误提示，支持保存配对 XML、备注和上次选择，并在菜单中切换记录。账号输入框支持 Ctrl+A 全选，密码框获得焦点时自动全选，便于替换输入。

- [无线安装指南：电脑助手与官方设备端两条路线](docs/12-wireless-install.md)
- [软件打开与操作说明](docs/02-desktop.md)
- [配对文件准备](docs/01-prepare.md) · [常见错误](docs/04-troubleshooting.md)

电脑助手在电脑上签名，再通过 Wi-Fi 安装。首次准备配对文件可能需要 USB；官方 27+ 设备端免电脑路线的条件和操作见无线安装指南。

**SideKite 首次安装怎么选：**没有配对文件时，可用 [iLoader](https://iloader.app) 经 USB 连接并信任电脑，导入官方 SideKite IPA 完成签名安装；已有有效 Remote Pairing 时，可用本项目无线助手。助手的“首次无线安装”指**应用尚未安装、配对已经准备好**。已有正常 SideStore 时也可直接导入 IPA 安装，详细步骤见[首次安装与配对准备](docs/01-prepare.md#sidekite-首次安装没有配对文件时怎么选)。

### 电脑客户端下载

四个平台同时提供**安装版与便携 ZIP**，均内置运行依赖和签名工具，无需另装 Python 或 Rust，也无需登录 GitHub。安装版按系统向导安装；便携版解压后保留完整文件夹并运行。

`main` 分支构建成功后，由 [云端发布工作流](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/actions/workflows/publish-from-run.yml) 直接获取构建产物、校验并上传到最新 Release；发布附件无需经过本地中转。

[安装版构建工作流](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/actions/workflows/build-installers.yml) 直接复用同一云端构建的便携产物，生成安装包并检查安装后的启动；安装版使用独立校验清单，保留原有 ZIP 和校验文件。

| 电脑系统 | 安装版 | 便携版 |
| --- | --- | --- |
| Windows x86_64 | [Setup.exe](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-windows-x86_64-setup.exe) | [ZIP](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-windows-x86_64.zip) |
| macOS Apple Silicon（M 系列） | [DMG（ARM）](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-arm64.dmg) | [ZIP（ARM）](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-arm64.zip) |
| macOS Intel | [DMG（Intel）](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-x86_64.dmg) | [ZIP（Intel）](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-x86_64.zip) |
| Linux x86_64 | [.deb（Ubuntu 24.04+／兼容 Debian）](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-linux-x86_64.deb) | [ZIP](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-linux-x86_64.zip) |

安装与卸载步骤见[电脑助手说明](docs/02-desktop.md)。Linux 安装包要求 glibc 2.39 或以上。

[全平台正式版与 SHA256 校验清单](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/tag/v1.3.0)。正式版通过各平台构建和启动检查，真实设备无线安装仍需验证。

## 入口二：LiveContainer 的三种安装方案

| 方案 | 主要用途 |
| --- | --- |
| **官方 LC＋SideStore 一体包** | 沿用官方版本与现有设置，由内置 SideStore 续签 |
| **Ultimate 三合一** | 一个包集中提供 LC、SideStore 和 JIT |
| **SideKite＋LC** | 可先保留原一体包演示，再按需由 SideKite 管理 LC 的签名续签 |

- [三种方案的下载、安装、设置与续签](docs/09-install-and-renewal-options.md)
- [官方 LC 3.8.18＋SideStore 详细设置](docs/10-LC%203.8.18%20设置整理.md)
- [SideStore 配对、登录与续签](docs/03-sidestore.md)

三种方案分别说明系统、网络和配对条件。自动续签与免 VPN 是两项能力，需要分别确认。

无线助手由本项目开发，软件在 [GitHub Actions](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/actions/workflows/build.yml) 编译。LC、Ultimate、SideKite 和官方设备端工具由各自上游维护，来源与许可证见 [说明](THIRD_PARTY.md)。

## 鸣谢

感谢以下项目的作者与维护者，为电脑助手的开发、打包以及设备端安装与续签教程提供基础工具和参考资料。

### 电脑助手的开发与构建

| 项目 | 主要用途 |
| --- | --- |
| [nab138/isideload（含 isidecli）](https://github.com/nab138/isideload) | Apple ID 认证、Apple 开发者接口、证书、描述文件和 IPA 签名；本项目保留上游源码并加入兼容补丁，编译为内置签名工具。 |
| [doronz88/pymobiledevice3](https://github.com/doronz88/pymobiledevice3) | Remote Pairing、无线设备通道、应用安装、小型配置备份和安装结果核验。 |
| [jkcoxson/idevice](https://github.com/jkcoxson/idevice) | isideload 所依赖的 iOS 设备通信库。 |
| [nab138/iloader](https://github.com/nab138/iloader) | Apple 登录兼容修复参考、Anisette 服务器配置复用，以及无配对时的 USB 首次安装入口。 |
| [LiveContainer/SideSign](https://github.com/LiveContainer/SideSign) | GrandSlam 客户端信息兼容处理参考。 |
| [python/cpython](https://github.com/python/cpython) | Python 运行环境及 tkinter 标准库。 |
| [tcltk/tk](https://github.com/tcltk/tk) | 跨平台桌面界面基础。 |
| [jaraco/keyring](https://github.com/jaraco/keyring) | 调用 Windows 凭据管理器、macOS 钥匙串和 Linux Secret Service 保存本机账号密码。 |
| [pyinstaller/pyinstaller](https://github.com/pyinstaller/pyinstaller) | 打包桌面界面、后台程序、签名工具及运行依赖。 |
| [jrsoftware/issrc（Inno Setup）](https://github.com/jrsoftware/issrc) | 制作 Windows Setup.exe 安装包。 |

### 设备端应用与教程参考

| 项目 | 主要用途 |
| --- | --- |
| [SideStore/SideStore](https://github.com/SideStore/SideStore) | 设备端签名、安装与续签，以及官方 IPA 下载来源。 |
| [LiveContainer/LiveContainer](https://github.com/LiveContainer/LiveContainer) | 容器应用运行、官方 LC＋SideStore 一体包与独立 LC 的下载和安装指南。 |
| [123huaiyy/LiveContainer-Ultimate](https://github.com/123huaiyy/LiveContainer-Ultimate) | Ultimate 三合一安装、设置与续签方案参考。 |
| [zhosix/sidekite](https://github.com/zhosix/sidekite) | SideKite 官方 IPA 来源，以及设备端签名、安装和续签路线。 |
| [zhosix/sidekitepair](https://github.com/zhosix/sidekitepair) | SideKite 配套的设备连接、配对及安装工具参考。 |
| [zhosix/ldprobe](https://github.com/zhosix/ldprobe) | 免 VPN 设备直连技术说明与公开测试条件参考。 |
| [jkcoxson/idevice_pair](https://github.com/jkcoxson/idevice_pair) | 经 USB 准备本设备 Remote Pairing 文件。 |
| [FrizzleM/SideInstaller](https://github.com/FrizzleM/SideInstaller) | 官方设备端安装路线与兼容条件参考。 |
| [FrizzleM/siboot](https://github.com/FrizzleM/siboot) | 设备端自配对、签名与首次安装流程参考。 |

各项目的具体来源、使用方式、修改补丁及许可证说明见 [THIRD_PARTY.md](THIRD_PARTY.md)。
