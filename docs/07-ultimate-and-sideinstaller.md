# 三合一 Ultimate 与 SideInstaller 的无线安装

2026-12-30 核对的第三方项目：[LiveContainer-Ultimate](https://github.com/123huaiyy/LiveContainer-Ultimate)，最新发布为 [v3.8.18.4-ultimate](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/tag/v3.8.18.4-ultimate)。它整合 LiveContainer、中文 SideStore、StikDebug / StikJIT；纯净版与 ThemeMod 版分别下载。

与官方 LC＋SideStore、SideKite＋独立 LC 的选择和安装步骤，见 [三种方案教程](09-install-and-renewal-options.md)。

## 已有 LC + SideStore，可以在设备上更新

项目 README 明确支持通过现有内置 SideStore 导入三合一 IPA 覆盖安装。更新时保持原签名账号及应用标识，并选择 **Keep App Extensions（保留扩展）**。先在 LC 导出重要客体数据和配对文件；上游对保留数据的说明不能替代自己设备上的安装后核验。

本仓库电脑助手也使用通用 IPA 签名和安装流程，没有写死 LC 版本；三合一包只有通过 Bundle ID、Team、设备描述文件等检查，才会进入安装。已有应用选择覆盖更新；设备已有有效 Remote Pairing、尚无 LC 时可选择首次无线安装。新流程尚未用这份第三方 IPA 完成真实设备实测。

## SideInstaller 是另一个设备端安装工具

[SideInstaller 官方安装网页](https://sideinstaller.net/install.html) 的入口安装的是 **SideInstaller 本身**，并非直接安装三合一。装好 SideInstaller 后，可以导入自选 IPA，或使用它的 `sideinstaller://install?url=...` 功能安装三合一文件。官方项目说明见 [FrizzleM/SideInstaller](https://github.com/FrizzleM/SideInstaller)。

最新 siboot 还支持直接从「文件」或链接安装自选 IPA，可以直接导入三合一，无需先安装 SideInstaller。完整步骤见 [官方首次免电脑路线](08-no-computer.md)。

| 设备情况 | 官方当前说明 |
| --- | --- |
| iOS / iPadOS 27+ | 使用 a-Shell mini / a-Shell、WireGuard Loopback 和 siboot，在设备上自配对并安装 SideInstaller，可不使用电脑 |
| iOS / iPadOS 26.4–26.x | 通常需要电脑预先生成 Remote Pairing 文件，再导入 SideInstaller |
| iOS / iPadOS 17.4–26.3 | 通常需要预先取得电脑生成的配对文件 |
| 已有可用 SideStore | 可以优先通过现有 SideStore 导入三合一 IPA，不必重新走 SideInstaller 首次安装 |

它的当前设备端引导使用自己的 Apple 账号签名，安装页另保留 Legacy 企业证书方式；这两条安装路径有不同条件。SideInstaller 的连接取决于系统、配对格式和 Loopback 配置，按当前官方页面操作。

三合一项目还宣称支持本机无线自配对、在部分新系统直连可用时免回环续签；这些是上游能力说明，不能据此承诺任何系统和网络都免配对、免 VPN 或从零免电脑。保持现有成功配置，再按具体系统和失败阶段处理。

只用三合一、关闭全部 VPN 的操作条件见 [三种方案教程](09-install-and-renewal-options.md)。目前 [#18](https://github.com/123huaiyy/LiveContainer-Ultimate/issues/18)仍在请求整合 SideKite 作者的免回环技术，没有维护者确认已整合；不能将两个项目的免 VPN 能力视为相同。

本页依据上游文档整理，具体支持情况以设备系统、安装包版本和实际连接结果为准。
