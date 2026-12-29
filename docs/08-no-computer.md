# 官方路线：首次完全免电脑

依据 [SideInstaller](https://github.com/FrizzleM/SideInstaller#how-to-use-it) 和 [siboot](https://github.com/FrizzleM/siboot#how-to-use-it) 的官方说明整理。此路线在 iPhone / iPad 上完成自配对、签名和安装，不使用本项目电脑助手。

## 适用条件

| 系统 | 能否从零首次免电脑 |
| --- | --- |
| iOS / iPadOS 27+ | 官方支持设备自配对 |
| iOS / iPadOS 17.4–26.x | SideInstaller 仍需预先取得电脑生成的配对文件，不能把它当成从零免电脑 |
| 更早系统 | 不在本文 SideInstaller 路线支持范围内 |

需要 Wi-Fi、自己的 Apple ID 和双重验证设备；从 App Store 安装 [a-Shell mini](https://apps.apple.com/app/id1543537943) 和 [WireGuard](https://apps.apple.com/app/id1441195209)。完整 a-Shell 也可使用。

## 按顺序操作

1. 在设备 Safari 打开 [官方安装页](https://sideinstaller.net/install.html)，下载页面提供的 Loopback.conf。
2. WireGuard → **＋ → 从文件或压缩包创建**，选择 Loopback.conf，允许添加 VPN 配置并开启 Loopback。
3. 打开 a-Shell mini，执行官方安装命令：

   ```sh
   curl -fsSL https://raw.githubusercontent.com/FrizzleM/siboot/main/ashell/install.sh | sh
   ```

4. 允许 a-Shell 访问本地网络。siboot 打开后，在 Install 页面选择目标应用并开始安装。
5. 首次使用点击 **Start pairing**，保持显示配对码的画中画开启。进入 **设置 → 隐私与安全性 → 开发者模式**，按提示开启开发者模式；如需重启，重启后返回 siboot 继续。
6. 当 siboot 等待配对时，在开发者模式页面底部选择 **Pair with siboot**，输入设备密码和六位配对码，完成后返回 a-Shell。
7. 输入自己的 Apple ID、账户密码和双重验证码，等待签名安装。首次安装后按提示在 **设置 → 通用 → VPN 与设备管理** 中信任应用。

开发者模式或 Pair with siboot 暂未显示时，先启动 Start pairing，允许本地网络访问并保持画中画运行；该入口要求 27+。

## 安装三合一

在 siboot 的 Install 页面选择「文件」或 IPA 链接，导入 [Ultimate 三合一](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/latest)。siboot 支持安装自选 IPA，所以无需先安装 SideInstaller。

也可以先用 siboot 安装 SideInstaller，再在 SideInstaller 中导入三合一 IPA。保持所需的 Loopback 连接，安装或刷新时如询问扩展，选择 **Keep App Extensions**。

## 安装完成后

打开 LC，按其提示核对配对文件，进入 SideStore 登录原签名 Apple ID，手动 Refresh 一个应用并确认有效期延长。首次安装成功不代表后台自动续签已验证。

如果互联网访问依赖另一个 VPN，注意设备同时只能运行一个 VPN；下载和 Loopback 连接按官方页面提示切换。不要把企业证书网页安装与设备自配对混为一谈：网页把应用装上，不会自动解决旧系统的配对要求。

本文记录官方支持范围，尚未通过本项目对所有系统执行首次安装实测。返回 [首页选择另一条路线](../README.md)。
