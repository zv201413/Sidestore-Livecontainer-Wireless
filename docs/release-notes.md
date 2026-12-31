### 直接下载（全平台统一 ZIP）

| 平台 | 完整客户端（内置签名工具） | 校验清单 |
| --- | --- | --- |
| Windows x86_64 | [LCWireless-windows-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v0.2.0-preview.1/LCWireless-windows-x86_64.zip) | [SHA256SUMS-windows-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v0.2.0-preview.1/SHA256SUMS-windows-x86_64.txt) |
| macOS Apple Silicon（M 系列） | [LCWireless-macos-arm64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v0.2.0-preview.1/LCWireless-macos-arm64.zip) | [SHA256SUMS-macos-arm64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v0.2.0-preview.1/SHA256SUMS-macos-arm64.txt) |
| macOS Intel | [LCWireless-macos-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v0.2.0-preview.1/LCWireless-macos-x86_64.zip) | [SHA256SUMS-macos-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v0.2.0-preview.1/SHA256SUMS-macos-x86_64.txt) |
| Linux x86_64 | [LCWireless-linux-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v0.2.0-preview.1/LCWireless-linux-x86_64.zip) | [SHA256SUMS-linux-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v0.2.0-preview.1/SHA256SUMS-linux-x86_64.txt) |

---

LC Wireless 将设备检查、电脑签名、Remote Pairing 无线连接、安装和结果核验合并到一个桌面窗口，可直接输入 Apple 双重验证码。选择 IPA 和配对文件，填写设备地址及账号，即可一键执行；应用标识、团队和端口通常自动处理。

按自己的系统下载 Linux x86_64、Windows x86_64、macOS Apple Silicon 或 Intel 完整软件包，四个平台统一使用 ZIP，右键解压后即可打开，使用对应 SHA256SUMS 文件校验。Linux 运行 `LCWireless/LCWireless`，Windows 双击 `LCWireless.exe`，macOS 打开 `LCWireless.app`。

本次补齐全平台公众下载，四个平台使用同一版本源码。发布页只提供 4 个完整客户端和 4 个 SHA256 校验清单；签名工具已内置，不需要另外下载。各平台执行源码测试、GUI 启动检查、签名工具编译和完整客户端打包启动检查；发布前核验全部 8 个下载附件及 SHA256。今后默认构建四个平台，推送版本标签自动发布完整下载集。

二进制与桌面软件均由 GitHub Actions 在对应系统上编译打包。签名工具基于 isideload，保留完整源码、MIT 许可证与上游修改补丁。软件支持覆盖更新及已有有效 Remote Pairing 时的首次无线安装，配对准备见仓库教程。macOS 包未经 Developer ID 公证。

自动备份只包含小型配置文件，请先导出重要容器数据。安装后在设备上核对版本、配对与续签结果。

这是预览版。云端构建和启动检查通过不代表真实设备签名安装已经验证；各平台首次无线安装与覆盖更新仍需设备实测。
