# LiveContainer + SideStore 无线安装教程

推荐使用 **Ultimate 三合一**：把 LiveContainer、SideStore 和 StikDebug / StikJIT 放在一个应用里，方便在 iPhone / iPad 上安装应用、续签和使用 JIT。

**已有可正常使用的 LiveContainer + SideStore，可以直接在设备上覆盖更新，无需先安装 SideInstaller。** 完全没有安装的用户，先看下方的首次安装入口。

## 1. 下载三合一

前往 [三合一下载页](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/latest)，选择一个版本：

| 版本 | 适合谁 | 下载 |
| --- | --- | --- |
| Ultimate 纯净版 | 只需要三合一功能，推荐优先选这个 | [下载 IPA](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/latest/download/LiveContainer-SideStore-3.8.18-Ultimate.ipa) |
| Ultimate-ThemeMod | 需要内置主题、Mod 和悬浮切换 | [下载 IPA](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/latest/download/LiveContainer-SideStore-3.8.18-Ultimate-ThemeMod.ipa) |

两个版本共用应用标识，选择一个即可。下载链接指向三合一项目的正式发布页。

## 2. 更新前准备

1. 在原 LC 中导出重要应用数据，保存自己的配对文件。
2. 确认原内置 SideStore 能正常登录、安装或刷新应用。
3. 继续使用原来签名安装这份 LC 的 **同一个 Apple ID**。

保留原应用，在它的基础上覆盖更新。

## 3. 用现有 SideStore 安装

1. 打开原 LC，进入内置 **SideStore → 我的应用（My Apps）**。
2. 点击 **＋**，从「文件」中选择刚下载的三合一 IPA。
3. 如果询问是否保留扩展，选择 **Keep App Extensions（保留扩展）**。
4. 等待安装完成，再打开 LC，检查原应用和数据是否可用。

如果出现应用标识不匹配、安装错误或原应用没有被覆盖，先按 [详细升级说明](docs/07-ultimate-and-sideinstaller.md) 核对，不要先卸载原应用。

## 4. 配对并验证续签

1. 按系统要求开启 **设置 → 隐私与安全性 → 开发者模式**。
2. 打开 LC → **设置 → 性能与 JIT 中心**，按页面提示核对或同步本设备的配对文件，并检查设备连接。
3. 进入内置 SideStore，确认配对有效，登录原签名 Apple ID。
4. 手动 **Refresh** 一个应用，确认到期时间延长。

免费账号签名通常约 7 天，需要定期续签。需要 JIT 的应用，再按 [三合一项目的 JIT 教程](https://github.com/123huaiyy/LiveContainer-Ultimate/blob/main/docs/JIT配置教程.md) 设置。

已有可用的配对和网络配置时，可以先沿用。三合一是否能自配对、免回环 VPN，取决于系统版本和实际连接情况；集成在一个应用里并不表示所有设备都能免电脑首次安装。

## 设备上还没有 LC？

- **电脑首次安装**：按 [首次安装指南](docs/01-prepare.md#完全没有安装时)，用 iLoader 完成安装与配对。
- **想从设备端开始安装**：看 [SideInstaller 的适用条件](docs/07-ultimate-and-sideinstaller.md#sideinstaller-是另一个设备端安装工具)，再按 [官方安装网页](https://sideinstaller.net/install.html) 操作。

两种入口的要求不同，按自己的系统版本选择。已有 SideStore 的用户直接按上面的升级步骤操作。

## 常见问题与备用工具

- [SideStore 配对、登录与续签](docs/03-sidestore.md)
- [常见错误排查](docs/04-troubleshooting.md)，含 jkcoxson 连接、密码和 Anisette 错误
- [三合一升级与 SideInstaller 详细说明](docs/07-ultimate-and-sideinstaller.md)
- [电脑无线安装助手](docs/02-desktop.md)：用于电脑签名和覆盖更新，仍处于试用阶段；当前 GitHub 构建包见 [Actions](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/actions/workflows/build.yml)
- [命令行用法](docs/05-cli.md) · [源码与许可证](THIRD_PARTY.md)

本仓库整理操作教程，并保留电脑助手作为备用方案；三合一由 [LiveContainer-Ultimate](https://github.com/123huaiyy/LiveContainer-Ultimate) 项目维护。以上三合一步骤依据上游说明整理，尚未在所有系统版本上实测。
