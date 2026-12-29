# 准备条件与首次安装

电脑助手支持已有 LiveContainer + SideStore 的覆盖更新，以及设备已有有效 Remote Pairing 时的首次无线安装。无线安装从电脑传输已签名应用；设备端续签在 SideStore 中延长签名有效期。

## 准备自己的文件

- Linux、Windows 或 macOS 桌面电脑和 iPhone / iPad，连接可互通的同一局域网。推荐 Ubuntu 24.04、Windows 10/11、macOS 15+。
- 覆盖更新时使用原签名 Apple ID。工具会自动读取原应用的 Bundle ID 和 Team ID，多份应用或读取失败时再手动核对；首次安装不要求已有 LC。
- 从 [LiveContainer 官方 Releases](https://github.com/LiveContainer/LiveContainer/releases) 下载文件名包含 `+SideStore` 的一体 IPA，或选择 [Ultimate 三合一](07-ultimate-and-sideinstaller.md)。原独立 LiveContainer IPA 的使用方式不同。
- 自己设备的 **Remote Pairing** 文件，以及设备当前 Wi-Fi 地址和 Remote Pairing 端口。
- 自己的 Apple 账户密码，以及能接收双重验证码的受信任设备。使用 Apple 账户登录密码，按软件认证流程完成 2FA。

Remote Pairing 无线流程依赖 iOS / iPadOS 17+ 的设备服务；本文没有对所有系统版本做覆盖测试。开发者模式、设备支持和首次安装条件，以当前 [LiveContainer 官方指南](https://livecontainer.github.io/zh-CN/docs/installation/lc_sidestore) 为准。

## 完全没有安装时

先选择 [官方免电脑路线](08-no-computer.md) 或电脑路线。官方从零免电脑要求 iOS / iPadOS 27+。

使用电脑助手但还没有 Remote Pairing 文件时，可以用 [idevice_pair](https://github.com/jkcoxson/idevice_pair/releases/latest) 经 USB 连接设备，信任电脑，选择 **Remote pairing → Create → Save to file**；也可以从 iLoader 的 **Manage Pairing File → Export** 导出。首次生成文件可能需要 USB，此后的签名与安装可通过 Wi-Fi 执行。按设备提示完成开发者信任及开发者模式。

已有配对文件、尚未安装 LC 的设备，在助手中选 **首次无线安装**。已经安装 LC 的设备选 **覆盖更新**，不要卸载原 LC。

在内置 SideStore 的 **Settings → Pairing File Management** 找到 Remote Pairing 的生成、导入或导出入口；不同版本菜单会变化。按页面提示生成或选中本设备的文件，导出至自己的电脑。若当前版本无法生成或导出，按该版本官方配对流程处理，不能把旧 Lockdown 文件改名后当作 Remote Pairing 文件。

本次实际使用的 Remote Pairing plist 包含 `UDID`、`identifier`、`private_key`、`public_key`。工具只读取格式是否匹配，不在日志打印密钥。**不要使用别人的文件，也不要把自己的文件上传到公共仓库。**

## 网络和备份

查看设备：设置 → Wi-Fi → 当前网络的详细信息，取得当前 IPv4 地址。端口通常由工具自动查找；自动查找失败时，从设备的 Remote Pairing 页面核对实际端口并在高级选项填写。49152 是默认尝试端口，地址和端口都不是对所有设备固定的值。

保持设备解锁并唤醒；关闭访客网络隔离。若代理会接管局域网连接，为设备的局域网地址配置直连，保留 SideStore 所需的回环规则。电脑安装结束后工具退出无线通道；iPad 日常续签仍由 SideStore 自己建立设备通道。

更新前，在 LC 内导出重要客体应用数据，保存配对文件。软件自动备份的是可访问的小型配置文件，不能替代完整应用数据备份。免费开发者签名通常约 7 天，到期打不开时可能需要电脑恢复。
