# 无线安装：电脑助手与官方设备端路线

这是 **Sidestore-Livecontainer-Wireless** 的安装工具入口。已有配对文件时，可用电脑助手通过 Wi-Fi 安装官方 LiveContainer＋SideStore 或 Ultimate 三合一；符合系统条件时，也可以使用官方设备端工具首次免电脑安装。

如果还没决定使用哪个安装包，先看 [LiveContainer 的三种安装与续签方案](09-install-and-renewal-options.md)。电脑助手也提供 SideKite 官方 IPA 的下载与签名安装入口；SideKite 安装后的设置与管理独立 LC 的步骤在该指南的方案 C。

## 1. 选择无线安装路线

| 路线 | 适合谁 | 操作方式 |
| --- | --- | --- |
| **本项目电脑助手** | 有电脑，希望在一个窗口完成签名与无线安装 | 准备 IPA、Remote Pairing、设备地址和 Apple ID，点击「签名并无线安装」 |
| **SideKite 无配对首次安装** | 没有配对文件，但可使用 USB 连接电脑 | 先用 [iLoader](https://iloader.app) 连接并信任电脑，导入官方 SideKite IPA 签名安装；之后可导出 Remote Pairing 用于无线助手 |
| **官方设备端路线** | iOS／iPadOS 27+，希望首次安装完全免电脑 | a-Shell＋siboot 完成自配对、签名和安装，也可先装 SideInstaller |

电脑助手首次准备配对文件可能需要 USB 一次，之后可通过 Wi-Fi 安装。较早系统使用官方设备端工具，通常仍需先取得电脑生成的配对文件。无线安装、首次完全免电脑，以及日常续签免 VPN，分别看各自条件。

**“首次无线安装”要求目标应用尚未安装、Remote Pairing 已准备好。**没有配对文件时不能直接用当前无线助手从零安装 SideKite；有 USB 可先用 iLoader，已有正常 SideStore 也可直接导入 IPA。步骤见[首次安装与配对准备](01-prepare.md#sidekite-首次安装没有配对文件时怎么选)。

## 2. 下载要安装的 IPA

| 安装包 | 下载入口 |
| --- | --- |
| 官方 LiveContainer＋SideStore | [官方发布页](https://github.com/LiveContainer/LiveContainer/releases)，选择文件名包含 +SideStore 的 IPA |
| 官方 Nightly 一体包（下载后核对版本） | [Nightly IPA](https://github.com/LiveContainer/LiveContainer/releases/download/nightly/LiveContainer%2BSideStore.ipa) |
| Ultimate 三合一纯净版 | [下载 IPA](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/latest/download/LiveContainer-SideStore-3.8.18-Ultimate.ipa) |
| Ultimate-ThemeMod 主题版 | [下载 IPA](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/latest/download/LiveContainer-SideStore-3.8.18-Ultimate-ThemeMod.ipa) |
| SideKite | [官方最新正式版发布页](https://github.com/zhosix/sidekite/releases/latest)，选择 IPA 附件；无线助手可自动查询下载 |

Nightly 会滚动更新，下载后核对实际版本；2026-12-30 核对时官方稳定版 latest 指向 3.8.0。三合一两个版本共用应用标识，选择一个。覆盖更新前导出重要应用数据、保存配对文件，并沿用原签名 Apple ID。

## 3. 电脑助手：签名＋Wi-Fi 安装

### 下载软件

- [Windows、macOS（M 系列／Intel）、Linux 完整客户端下载](02-desktop.md#下载与打开)
- [全平台正式版与 SHA256 校验清单](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/tag/v1.2.0)

所有平台均可直接下载，无需登录 GitHub。按电脑系统选择安装版或便携 ZIP，按[电脑助手说明](02-desktop.md#下载与打开)安装或解压运行。

### 操作顺序

1. 打开 LC Wireless，电脑与设备连接同一局域网，保持设备解锁。
2. 准备 [本设备的 Remote Pairing 文件](01-prepare.md)、设备当前 Wi-Fi 地址和 IPA。
3. 按所选应用选择 **覆盖更新已有 LC／SideStore／SideKite**，或 **首次无线安装（已有配对文件）**。
4. 选择 IPA 和配对文件，填写设备地址、自己的 Apple ID 和账户密码，点击 **签名并无线安装**。
5. 如需双重验证，在同一窗口输入验证码并发送，等待安装结果。
6. 安装后打开 LC，按提示完成开发者信任，核对应用、数据与版本，再进行设备端登录和续签验证。

软件依次检查设备、查找无线端口、确定应用标识和签名团队、签名、无线安装并核验结果。覆盖更新会先备份小型配置；首次安装遇到已有所选目标应用会停止。特殊情况再打开高级选项填写 Bundle ID、Team ID 或端口。

详细操作见 [电脑助手教程](02-desktop.md)。

## 4. 官方设备端路线：27+ 首次免电脑安装

1. 确认设备是 **iOS／iPadOS 27 或更新版本**，连接 Wi-Fi。
2. 按 [SideInstaller 官方安装页](https://sideinstaller.net/install.html)准备 a-Shell mini 和 WireGuard，导入并开启所需 Loopback。
3. 在 a-Shell mini 运行官方提供的 siboot 安装命令，允许访问本地网络。
4. 按提示完成本机配对、开启开发者模式，输入自己的 Apple ID 和双重验证码。
5. 在 siboot 选择 LiveContainer＋SideStore，或从「文件」选择三合一 IPA；也可以先安装 SideInstaller，再由它导入 IPA。

完整步骤见 [官方免电脑路线](08-no-computer.md)。这些工具由上游维护，本项目提供操作指引；这条首次安装流程需要的 Loopback，不代表所有方案日常续签都必须使用同一配置。

## 5. 已有可用 SideStore 时直接更新

可以在 **SideStore → 我的应用 → ＋** 导入相应 IPA 更新，不必重新走首次安装。更新 LC 一体包或 Ultimate 时，如果询问是否保留扩展，选择 **Keep App Extensions／保留扩展**。

升级三合一的具体条件见 [Ultimate 与 SideInstaller](07-ultimate-and-sideinstaller.md)。

## 6. 安装后登录与续签

在官方一体包或 Ultimate 的内置 SideStore 中，选择本设备的配对文件，登录原签名 Apple ID，手动刷新 LC 本体并确认有效期延长。电脑端登录成功不会自动登录设备端 SideStore。

- [SideStore 配对、登录与续签](03-sidestore.md)
- [LC 3.8.18＋SideStore 详细设置](10-LC%203.8.18%20设置整理.md)
- [常见问题：无线连接、jkcoxson、密码和 Anisette](04-troubleshooting.md)
- [命令行与源码运行](05-cli.md)

如果要比较 SideKite＋LC 或测试免 VPN 自动续签，进入 [三种方案指南](09-install-and-renewal-options.md)。

[返回项目首页](../README.md)
