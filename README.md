# LC Wireless：电脑签名与无线安装助手

把 **电脑签名、Remote Pairing 无线通道、配置备份、覆盖安装和结果核验** 合成一个图形工具。选择 IPA 与自己的配对文件，检查原应用，填写原签名账号，点击 **「签名并无线安装」** 即可按顺序执行；双重验证码在同一窗口输入。

本项目来自 2026-12-29 的实际排查：Ubuntu 无线覆盖更新 LiveContainer **3.8.11 → 3.8.18** 成功，随后恢复内置 SideStore 的配对与登录。与 LiveContainer、SideStore、iLoader 上游没有官方隶属关系。

## 下载软件

- [GitHub Releases：下载完整桌面软件](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/latest)
- [Linux x86_64 桌面包](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/latest/download/LCWireless-linux-x86_64.tar.gz)
- [Windows x86_64 桌面包](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/latest/download/LCWireless-windows-x86_64.zip)
- [macOS Apple Silicon 桌面包](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/latest/download/LCWireless-macos-arm64.tar.gz)
- [macOS Intel 桌面包](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/latest/download/LCWireless-macos-x86_64.tar.gz)
- [GitHub Actions 构建记录](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/actions/workflows/build.yml)

**所有发布软件均由 GitHub Actions 在对应操作系统上编译和打包。**提供 Linux x86_64、Windows x86_64、macOS Apple Silicon 与 Intel 四种桌面包。推荐 Ubuntu 24.04、Windows 10/11 和 macOS 15 或更新版本；每个平台附带独立签名工具和 `SHA256SUMS-平台.txt`。

下载软件压缩包和校验文件到同一个文件夹，在该文件夹运行：

```bash
sha256sum --ignore-missing -c SHA256SUMS-linux-x86_64.txt
tar -xzf LCWireless-linux-x86_64.tar.gz
./LCWireless/LCWireless
```

Windows 解压后双击 `LCWireless/LCWireless.exe`；macOS 解压后打开 `LCWireless.app`。具体步骤和各平台校验命令见 [桌面软件教程](docs/02-desktop.md)。保留完整文件夹或 `.app`；签名工具、后台任务和运行依赖随完整包提供。

## 开始操作

1. 先看 [准备条件与首次安装](docs/01-prepare.md)。这个工具用于已有 LC 的覆盖更新；完全没有 LC 或 Remote Pairing 的用户，先走官方首次安装流程。
2. 按 [桌面软件使用教程](docs/02-desktop.md) 填写信息、检查无线连接，再一键签名安装。
3. 安装后按 [内置 SideStore 登录与设备端续签](docs/03-sidestore.md) 恢复配对选择、网络和 Apple 登录。
4. 遇到错误看 [按失败阶段排查](docs/04-troubleshooting.md)。命令行操作见 [进阶教程](docs/05-cli.md)。
5. 想使用新的三合一包或手机端首次安装，见 [Ultimate 与 SideInstaller](docs/07-ultimate-and-sideinstaller.md)。

电脑签名用的是自己的 Apple ID，iPad 内置 SideStore 也继续使用原签名账号。电脑登录成功不会替代 iPad 上的登录。

## 功能与实测范围

| 能力 | 软件行为 / 验证情况 |
| --- | --- |
| 电脑签名 | 使用基于 `nab138/isideload` 修改的 `isidecli`；不把密码放进命令行参数 |
| 无线通道 | 使用自己的 Remote Pairing 文件，经用户态 RSD 隧道连接设备，不要求管理员权限 |
| 覆盖更新 | 安装前核对 Bundle ID、Team、设备 UDID 和描述文件有效期，自动备份小型配置文件 |
| 数据核验 | 对比安装前后版本、配置文件存在情况与哈希；备份不包含全部客体应用、Keychain 或 App Group |
| 日常续签 | 在 iPad 内置 SideStore 完成；需另行核对 Refresh 后有效期延长 |
| 新图形界面 | 构建流程执行离线身份检查测试和界面启动检查；新发布版尚未重复执行真实设备覆盖安装 |

原实际安装回执显示：原签名身份及设备描述文件匹配、安装成功、原 Documents 目录项存在、8/8 份配置文件仍在；**数据容器路径有变化，不能据此声称所有数据完全不变**。用户确认升级后的 LC 能打开，Pairing 变为 Verified，并在网络和密码修正后确认登录成功。详见 [验证与来源](docs/06-evidence.md)。

账户密码只用于本次进程，界面启动任务后清空密码输入框。签名库会在本机系统钥匙串保存认证状态与签名材料；配对文件、签名后的应用、备份和回执留在自己的电脑。

## 源码与 GitHub 构建

桌面入口：[scripts/desktop.py](scripts/desktop.py)。无线后端：[scripts/wireless.py](scripts/wireless.py)。签名源码：[vendor/isideload](vendor/isideload)。上游基线与许可证见 [THIRD_PARTY.md](THIRD_PARTY.md)，修改差异见 [patches/isideload-lc-public.patch](patches/isideload-lc-public.patch)。

推送到 `main` 会在 GitHub 构建可下载的 Actions artifact；推送 `v*` 标签会构建并上传 GitHub Release。没有把本地编译结果提交进仓库。
