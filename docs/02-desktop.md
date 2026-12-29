# 桌面软件使用教程

电脑助手用于需要电脑签名和覆盖更新的情况；已有可正常使用的 SideStore，优先按 [首页三合一教程](../README.md) 在设备上更新。

当前助手仍处于试用阶段，尚未发布正式 Release。可从 [GitHub Actions](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/actions/workflows/build.yml) 中已成功的平台任务下载对应 artifact（需要登录 GitHub），解压后取得软件包和校验文件，再解压完整软件文件夹或 `.app`。不要从尚未成功的任务下载。电脑签名和无线安装在同一个窗口完成。

## 按系统打开软件

| 系统 | 软件包 | 打开方式 |
| --- | --- | --- |
| Linux x86_64 | `LCWireless-linux-x86_64.tar.gz` | 解压后运行 `LCWireless/LCWireless` |
| Windows x86_64 | `LCWireless-windows-x86_64.zip` | 解压后双击 `LCWireless/LCWireless.exe` |
| macOS Apple Silicon | `LCWireless-macos-arm64.tar.gz` | 解压后将 `LCWireless.app` 拖入「应用程序」并打开 |
| macOS Intel | `LCWireless-macos-x86_64.tar.gz` | 同上，使用 Intel 包 |

macOS 在「关于本机」查看芯片：Apple M 系列选 arm64，Intel 选 x86_64。macOS 包没有 Apple Developer ID 公证；若系统要求确认来源，在「隐私与安全性」中针对本应用使用系统提供的打开操作。无需关闭整个系统的安全设置。

Linux 校验：`sha256sum --ignore-missing -c SHA256SUMS-linux-x86_64.txt`。macOS 校验：`shasum -a 256 LCWireless-macos-arm64.tar.gz`，与对应 `SHA256SUMS-macos-arm64.txt` 比较。Windows PowerShell 校验：`Get-FileHash .\LCWireless-windows-x86_64.zip -Algorithm SHA256`，与 `SHA256SUMS-windows-x86_64.txt` 比较。

完整包包含原生后台任务与签名工具，Windows 用户无需另外配置 Python 或 OpenSSL。允许本应用访问设备所在的局域网，保持 iPad 解锁并核对网络互通。

## 填写窗口

| 输入项 | 填什么 |
| --- | --- |
| IPA 一体包 | 官方 `LiveContainer+SideStore.ipa` 文件 |
| Remote Pairing 文件 | 从自己设备导出的 Remote Pairing plist |
| iPad Wi-Fi 地址 | 自己设备当前局域网地址 |
| Remote Pairing 端口 | SideStore 页面显示的端口；本次是 `49152` |
| 原应用 Bundle ID | 已安装 LC 的完整签名标识，包括原后缀 |
| 原签名 Team ID | 原签名账号对应的开发团队标识 |
| 签名 Apple ID | 原来安装这份 LC 的自己的账号 |
| Apple 账户密码 | 该账号的正确密码，界面遮挡显示 |
| 电脑 Anisette 服务器 | 默认 `ani.iloader.app`，是本次电脑签名成功的来源 |
| 备份与结果目录 | 自己电脑上的私人目录，默认 `~/LCWireless` |

## 一键签名安装

1. 选择配对文件、填写 IP 和端口，点击 **检查无线连接 / 读取原应用**。找到唯一一份 LC 时会自动填写 Bundle ID 和 Team ID；有多份时，从日志选择自己要更新的那一份。未读到 Team 时，需要从自己的原安装记录核对。
2. 选择 IPA，填原签名 Apple ID 和密码。确认 Team 与原应用一致，先在 LC 导出重要客体数据。
3. 点击 **签名并无线安装**。确认窗口会再次显示覆盖更新及备份范围说明。
4. 电脑需要双重验证时，在界面底部输入验证码，点击 **发送**。签名器要求改发方式时，可按日志输入 `d`、`r` 或 `p<id>` 等认证指令。
5. 软件顺序执行签名、身份检查、无线连接、配置备份、覆盖安装、版本核验。完成后日志显示版本和本次结果目录。

每次任务使用独立目录，里面保存签名后的 `LiveContainer.app`、`config-backup/manifest.json` 和 `installation-receipt.json`。备份遍历有层数、数量和文件大小限制；查看 manifest 中 `skipped` 了解未读取的项目。应用标识或 Team 不匹配会停止安装，避免把另一份应用误当成原应用更新。

安装阶段失败或点击取消，设备可能已经执行部分操作。先点无线检查确认当前版本，查看回执，再决定下一步。不要在失败后先卸载原应用。

## 安装后还要做什么

打开 iPad 上的 LC，进入内置 SideStore。电脑认证不会自动登录内置 SideStore，继续按 [配对与登录教程](03-sidestore.md) 完成。成功登录后执行一次手动 Refresh，并核对有效期延长，才证明设备端续签完成。

## 从源码启动

源码启动需要 Python 3.13、Tk 和 `requirements.txt` 的依赖。优先下载完整 GitHub 桌面软件包，已包含签名工具。

开发者使用 `uv` 时可运行 `bash start.sh`。从 GitHub Actions artifact 取得单独签名工具，放到 `downloads/isidecli-linux-x86_64` 并 `chmod +x`；源码启动不会编译 Rust。需要新的二进制时运行仓库的 GitHub Actions 构建。
