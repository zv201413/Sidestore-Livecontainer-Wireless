LC Wireless v1.1.0 正式版压缩 IPA 选择区的字体与边距，增加 SideKite 最新正式版的自动下载与签名安装，提供四个平台的完整 ZIP 客户端，内置签名工具。

### 本次更新

- IPA 版本按钮采用较小的常规字体与紧凑边距，统一为两行文字，按文字长度分配宽度；在最小窗口下完整显示六个入口。
- 增加 SideKite（最新版）入口，每次安装时查询官方最新正式发布的 IPA 附件，不固定版本号或文件名，实际版本与附件名称显示在日志中。
- 支持识别、检查、首次签名安装与覆盖更新 SideKite；切换 LC、SideStore 与 SideKite 时清空旧目标身份。
- 最新发布查询失败、缺少 IPA 或存在多个 IPA 无法自动确定时，停止并提示重试或手动输入官方 IPA 直链，避免回退到旧版本。

保留 SideStore 与 LiveContainer＋SideStore 的稳定版／Nightly 入口、本地 IPA 导入、夜间模式、XML 配对管理与无线连接信号灯。四个平台由同一标签源码构建，附件在云端校验后直接上传 Release。

### 直接下载（全平台统一 ZIP）

| 平台 | 完整客户端（内置签名工具） | 校验清单 |
| --- | --- | --- |
| Windows x86_64 | [LCWireless-windows-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.1.0/LCWireless-windows-x86_64.zip) | [SHA256SUMS-windows-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.1.0/SHA256SUMS-windows-x86_64.txt) |
| macOS Apple Silicon（M 系列） | [LCWireless-macos-arm64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.1.0/LCWireless-macos-arm64.zip) | [SHA256SUMS-macos-arm64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.1.0/SHA256SUMS-macos-arm64.txt) |
| macOS Intel | [LCWireless-macos-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.1.0/LCWireless-macos-x86_64.zip) | [SHA256SUMS-macos-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.1.0/SHA256SUMS-macos-x86_64.txt) |
| Linux x86_64 | [LCWireless-linux-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.1.0/LCWireless-linux-x86_64.zip) | [SHA256SUMS-linux-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.1.0/SHA256SUMS-linux-x86_64.txt) |

---

LC Wireless 将设备检查、电脑签名、Remote Pairing 无线连接、安装和结果核验合并到一个桌面窗口，可直接输入 Apple 双重验证码。选择 IPA 和配对文件，填写设备地址及账号，即可一键执行；应用标识、团队和端口通常自动处理。

按自己的系统下载 Linux x86_64、Windows x86_64、macOS Apple Silicon 或 Intel 完整软件包，四个平台统一使用 ZIP，右键解压后即可打开，使用对应 SHA256SUMS 文件校验。Linux 运行 `LCWireless/LCWireless`，Windows 双击 `LCWireless.exe`，macOS 打开 `LCWireless.app`。

四个平台使用同一版本源码。发布页提供 4 个完整客户端和 4 个 SHA256 校验清单；签名工具已内置。各平台执行源码测试、GUI 检查、签名工具编译和完整客户端打包启动检查；发布前核验全部 8 个下载附件及 SHA256。

二进制与桌面软件均由 GitHub Actions 在对应系统上编译打包。签名工具基于 isideload，保留完整源码、MIT 许可证与上游修改补丁。软件支持覆盖更新及已有有效 Remote Pairing 时的首次无线安装，配对准备见仓库教程。macOS 包未经 Developer ID 公证。

`main` 构建成功后的附件由云端发布工作流直接校验并传送到最新 Release，无需本地中转。

自动备份只包含小型配置文件，请先导出重要容器数据。安装后在设备上核对版本、配对与续签结果。

本次发布为正式版。构建与界面检查的验证范围不包含真实设备签名、首次无线安装、覆盖更新和设备端续签；这些流程仍需在自己的设备上核对结果。
