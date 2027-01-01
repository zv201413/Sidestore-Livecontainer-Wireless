LC Wireless v1.3.0 完善 Apple ID 登录兼容性、配对文件保存与账号输入操作。四个平台同时提供安装版与便携 ZIP，均内置签名工具和运行依赖，SideKite 继续动态下载官方最新正式版。

### 本次更新

- 移植 [iLoader 2.4.9](https://github.com/nab138/iloader/releases/tag/v2.4.9) 所用的 GrandSlam 请求头修复，保留 Anisette 重新同步后的认证数据；内置签名工具更新为 `isidecli 0.2.0-lc.2`。
- 兼容自定义 Anisette 服务返回的客户端系统名称；仅对返回 HTTP 503 的初始请求进行有限重试，日志显示等待时间与失败阶段。
- 登录验证通过 Apple 账号与开发者会话后即可完成，不依赖姓名信息，也不替换已有会话凭据。修复中文日志编码问题，清理颜色控制码和原始错误 JSON，隐藏签名工具回显的账号与密码。
- 初始请求、密码证明、开发者会话和双重验证后的失败分别显示具体阶段，任务结束后保留最终错误，新任务清除上一任务的错误状态。
- 粘贴 XML 后保存配对记录与上次选择；下次打开恢复有效文件，可在“选择 / 管理”中切换已保存的 XML，并发现旧版本保存在结果目录中的记录。
- 增加可选配对备注，用易识别的名称显示设备；失效、损坏或超过大小限制的文件不会破坏菜单，保存和重新读取均检查 1 MB 限制。
- Apple ID 与密码输入框支持 Ctrl+A 全选，密码框获得焦点时自动全选，便于直接替换；选中密码不会导出到 X11 PRIMARY 剪贴板。

保留分栏界面、统一图标、显示密码、系统凭据存储、最大化布局与配对菜单收起修复；支持 SideStore 与 LiveContainer＋SideStore 的稳定版／Nightly、SideKite 最新版及本地 IPA 导入。四个平台由同一版本源码构建，附件在云端校验后直接上传 Release。

Linux 本地测试包已由用户确认 Apple ID 登录成功。本次云端构建检查四个平台的源码、界面、打包和启动；各平台真实账号、设备安装及续签仍以实际使用结果为准。

### 安装版下载

| 平台 | 安装包 | 校验清单 |
| --- | --- | --- |
| Windows x86_64 | [Setup.exe](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-windows-x86_64-setup.exe) | [SHA256SUMS-installers-windows-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/SHA256SUMS-installers-windows-x86_64.txt) |
| macOS Apple Silicon | [ARM DMG](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-arm64.dmg) | [SHA256SUMS-installers-macos-arm64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/SHA256SUMS-installers-macos-arm64.txt) |
| macOS Intel | [Intel DMG](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-x86_64.dmg) | [SHA256SUMS-installers-macos-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/SHA256SUMS-installers-macos-x86_64.txt) |
| Ubuntu 24.04+／兼容 Debian x86_64 | [.deb](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-linux-x86_64.deb) | [SHA256SUMS-installers-linux-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/SHA256SUMS-installers-linux-x86_64.txt) |

安装与卸载步骤见 [电脑助手说明](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/blob/main/docs/02-desktop.md)。Linux 安装包要求 glibc 2.39 或以上。

### 便携版下载

| 平台 | 完整客户端（内置签名工具） | 校验清单 |
| --- | --- | --- |
| Windows x86_64 | [LCWireless-windows-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-windows-x86_64.zip) | [SHA256SUMS-windows-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/SHA256SUMS-windows-x86_64.txt) |
| macOS Apple Silicon（M 系列） | [LCWireless-macos-arm64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-arm64.zip) | [SHA256SUMS-macos-arm64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/SHA256SUMS-macos-arm64.txt) |
| macOS Intel | [LCWireless-macos-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-x86_64.zip) | [SHA256SUMS-macos-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/SHA256SUMS-macos-x86_64.txt) |
| Linux x86_64 | [LCWireless-linux-x86_64.zip](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-linux-x86_64.zip) | [SHA256SUMS-linux-x86_64.txt](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/SHA256SUMS-linux-x86_64.txt) |

---

LC Wireless 将设备检查、电脑签名、Remote Pairing 无线连接、安装和结果核验合并到一个桌面窗口，可直接输入 Apple 双重验证码。选择 IPA 和配对文件，填写设备地址及账号，即可一键执行；应用标识、团队和端口通常自动处理。

按自己的系统下载 Linux x86_64、Windows x86_64、macOS Apple Silicon 或 Intel 完整软件包，四个平台统一使用 ZIP，右键解压后即可打开，使用对应 SHA256SUMS 文件校验。Linux 运行 `LCWireless/LCWireless`，Windows 双击 `LCWireless.exe`，macOS 打开 `LCWireless.app`。

四个平台使用同一版本源码。发布页保留 4 个便携 ZIP 和 4 个原校验清单，另提供 4 个安装包和 4 个安装版校验清单，共 16 个附件。各平台执行源码测试、GUI 检查、签名工具编译和完整客户端打包启动检查；安装版另检查安装位置中的客户端启动，Windows／Linux 同时检查卸载，macOS 检查镜像及应用复制后的启动。

二进制与桌面软件均由 GitHub Actions 在对应系统上编译打包。签名工具基于 isideload，保留完整源码、MIT 许可证与上游修改补丁。软件支持覆盖更新及已有有效 Remote Pairing 时的首次无线安装，配对准备见仓库教程。macOS 包未经 Developer ID 公证。

`main` 构建成功后的附件由云端发布工作流直接校验并传送到最新 Release，无需本地中转。

自动备份只包含小型配置文件，请先导出重要容器数据。安装后在设备上核对版本、配对与续签结果。

本次发布为正式版。构建与界面检查的验证范围不包含真实设备签名、首次无线安装、覆盖更新和设备端续签；这些流程仍需在自己的设备上核对结果。
