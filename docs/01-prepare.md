# 准备条件与首次安装

电脑助手支持 SideStore、LiveContainer＋SideStore 和 SideKite 的覆盖更新，以及设备已有有效 Remote Pairing 时的首次无线安装。“首次无线安装”指目标应用尚未安装、配对已经准备好。无线安装从电脑传输已签名应用，设备端签名续签按各应用的设置另行完成。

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

## SideKite 首次安装：没有配对文件时怎么选

SideKite 提供未签名 IPA，首次安装需要借助已有的签名安装入口。按当前条件选择：

| 当前条件 | 使用入口 | 配对与安装方式 |
| --- | --- | --- |
| **没有配对文件，有 USB 数据线** | [iLoader](https://iloader.app) | USB 连接设备并“信任电脑”，登录自己的 Apple ID，导入 SideKite 官方 IPA，完成首次签名安装；无需事先手动生成配对文件 |
| **已有本设备有效 Remote Pairing** | LC Wireless 无线助手 | 选择“SideKite（最新版）→ 首次无线安装”，填写配对文件、设备 Wi-Fi 地址和自己的账号，安装时自动查询并下载官方 IPA |
| **已有正常工作的 SideStore** | 设备上的 SideStore | 保持其设备通道可用，在“我的应用 → ＋”导入官方 IPA，用自己的账号签名安装 |

没有配对文件时，当前无线助手不能直接从零安装 SideKite；它不负责创建初始配对。“SideKite（最新版）”按钮只负责获取官方 IPA，XML 粘贴功能只负责导入现有配对记录。

### 用 iLoader 经 USB 完成首次安装

1. 从 [iLoader 官方网站](https://iloader.app)或[官方仓库](https://github.com/nab138/iloader)下载客户端，并按官方说明准备电脑端 USB 支持。
2. 用 USB 连接 iPhone／iPad，解锁设备，在设备提示中“信任电脑”。
3. 下载 [SideKite 最新正式版 IPA](https://github.com/zhosix/sidekite/releases/latest)，在 iLoader 登录自己的 Apple ID，选择导入 IPA，完成签名与安装。
4. 按设备提示完成开发者信任及开发者模式，打开 SideKite，再按应用引导配置其内部账号、设备连接和续签。

如果后续想改用无线助手，可从 iLoader 的 **Manage Pairing File → Export** 导出本设备的有效 **Remote Pairing**，或用 `idevice_pair` 经 USB 生成，再在无线助手中选用。SideKite 已安装时选择覆盖更新；尚未安装时选择首次无线安装。

iLoader 的 USB 安装与 SideKite 内部的设备连接是两个阶段；安装成功不代表 SideKite 内部配对或自动续签已经配置好。Remote Pairing 与 Classic／Lockdown 的用途也不同，按对应应用提示选择。

依据：[iLoader 官方使用说明与 Import any IPA 功能](https://github.com/nab138/iloader#how-to-use) · [SideKite 官方下载与安装说明](https://github.com/zhosix/sidekite#download-and-installation)。

Remote Pairing plist 应包含 `UDID`、`identifier`、`private_key`、`public_key` 等所需字段。工具只读取格式是否匹配，不在日志打印密钥。**不要使用别人的文件，也不要把自己的文件上传到公共仓库。**

## 网络和备份

查看设备：设置 → Wi-Fi → 当前网络的详细信息，取得当前 IPv4 地址。端口通常由工具自动查找；自动查找失败时，从设备的 Remote Pairing 页面核对实际端口并在高级选项填写。49152 是默认尝试端口，地址和端口都不是对所有设备固定的值。

保持设备解锁并唤醒；关闭访客网络隔离。若代理会接管局域网连接，为设备的局域网地址配置直连，保留 SideStore 所需的回环规则。电脑安装结束后工具退出无线通道；iPad 日常续签仍由 SideStore 自己建立设备通道。

更新前，在 LC 内导出重要客体应用数据，保存配对文件。软件自动备份的是可访问的小型配置文件，不能替代完整应用数据备份。免费开发者签名通常约 7 天，到期打不开时可能需要电脑恢复。
