# LiveContainer + SideStore 无线安装

两条路线，都可以安装 LiveContainer + SideStore，也可以选择 **Ultimate 三合一**（LiveContainer + SideStore + StikDebug / StikJIT）。

## 先选择安装方式

| 路线 | 适合谁 | 怎么操作 |
| --- | --- | --- |
| **一：官方设备端路线，首次完全免电脑** | iOS / iPadOS 27+，想从零开始、不用电脑 | a-Shell + siboot，在设备上自配对、签名和安装；也可先装 SideInstaller |
| **二：本项目电脑助手，一键签名＋无线安装** | 有电脑，想在一个窗口完成安装或覆盖更新 | 选择 IPA 和配对文件，填写设备地址及账号，点击「签名并无线安装」 |

**免电脑首次安装需要 27+。** 更早系统使用官方设备端工具仍需预先取得电脑生成的配对文件。我们的路线使用电脑，但安装通过 Wi-Fi；首次准备配对文件可能需要 USB 一次，之后可以无线安装。

## 下载要安装的 IPA

| 安装包 | 下载 |
| --- | --- |
| 官方 LiveContainer + SideStore | [官方 Releases](https://github.com/LiveContainer/LiveContainer/releases)，选文件名包含 +SideStore 的 IPA |
| Ultimate 三合一纯净版 | [下载 IPA](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/latest/download/LiveContainer-SideStore-3.8.18-Ultimate.ipa) |
| Ultimate-ThemeMod 主题版 | [下载 IPA](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/latest/download/LiveContainer-SideStore-3.8.18-Ultimate-ThemeMod.ipa) |

三合一两个版本共用应用标识，选择一个即可。覆盖更新前，先导出重要应用数据并保存配对文件；继续使用原签名 Apple ID。

## 路线一：官方免电脑首次安装

1. 确认设备是 **iOS / iPadOS 27 或更新版本**，连接 Wi-Fi。
2. 按 [SideInstaller 官方安装页](https://sideinstaller.net/install.html)，安装 a-Shell mini 和 WireGuard，导入并开启 Loopback。
3. 在 a-Shell mini 运行官方提供的 siboot 命令，允许访问本地网络。
4. 按提示完成设备自配对、开启开发者模式，输入自己的 Apple ID 和双重验证码。
5. 在 siboot 选择 LiveContainer + SideStore，或从「文件」选择三合一 IPA 安装；也可以先装 SideInstaller，再由它安装 IPA。

完整中文步骤见 [官方免电脑路线](docs/08-no-computer.md)。这条路线由官方工具完成，本项目提供操作指引。

## 路线二：我们的电脑助手，尽量一步完成

1. 下载并打开 [LC Wireless 试用软件](docs/02-desktop.md#下载与打开)。[Linux 完整软件包](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/desktop-preview-20261229/LCWireless-linux-x86_64.tar.gz) 可直接下载，无需登录 GitHub；其他平台见详细下载说明。
2. 电脑和设备连接同一局域网，保持设备解锁。准备 [本设备的 Remote Pairing 文件](docs/01-prepare.md) 和当前 Wi-Fi 地址。
3. 选择 **「覆盖更新已有 LC」** 或 **「首次无线安装（已有配对文件）」**。
4. 选择 IPA、配对文件，填写设备地址、Apple ID 和密码，点击 **「签名并无线安装」**。
5. 如需双重验证，在同一个窗口输入验证码，点击「发送」，等待安装结果。

软件自动检查设备、查找无线端口、确定应用标识与签名团队，再签名和安装。覆盖更新会先备份小型配置文件；首次安装遇到已有应用会停止。通常无需手动填写 Bundle ID、Team ID 或端口，多份 LC 等特殊情况再打开「高级选项」。

「一步完成」指电脑端检查、签名与无线安装合并在一次操作中。配对准备、Apple 双重验证，以及设备上的首次信任和 SideStore 登录仍按提示完成。桌面助手的新流程已通过离线测试，尚未完成真实设备安装验证。

## 安装后验证

打开 LC，检查应用和数据，再进入内置 SideStore，核对本设备配对并登录原签名 Apple ID。手动 **Refresh** 一个应用，确认有效期延长。免费账号签名通常约 7 天，需要定期续签。

三合一的配对和 JIT 设置见 [详细说明](docs/07-ultimate-and-sideinstaller.md)。是否能免回环 VPN，取决于系统版本和实际连接情况。

## 已有可正常使用的 SideStore？

可以直接在 **SideStore → 我的应用 → ＋** 导入三合一 IPA 覆盖更新，无需先安装 SideInstaller。安装或刷新时如果询问是否保留扩展，选择 **Keep App Extensions（保留扩展）**。

## 详细教程与常见问题

- [准备文件与配对](docs/01-prepare.md)
- [电脑助手操作与下载](docs/02-desktop.md)
- [官方免电脑路线](docs/08-no-computer.md)
- [SideStore 配对、登录与续签](docs/03-sidestore.md)
- [常见错误排查](docs/04-troubleshooting.md)，含 jkcoxson、密码和 Anisette 问题
- [三合一与 SideInstaller](docs/07-ultimate-and-sideinstaller.md)
- [命令行用法](docs/05-cli.md) · [源码与许可证](THIRD_PARTY.md)

官方设备端工具由 [FrizzleM](https://github.com/FrizzleM/SideInstaller) 维护，三合一由 [LiveContainer-Ultimate](https://github.com/123huaiyy/LiveContainer-Ultimate) 维护；本项目开发电脑无线助手并整理两条路线的教程，软件在 [GitHub Actions](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/actions/workflows/build.yml) 编译。
