# 按失败阶段排查

| 发生位置 / 错误 | 先处理什么 |
| --- | --- |
| 电脑软件找不到签名工具 | 下载完整桌面压缩包，保留整个目录；源码运行需另外下载 Release 签名工具 |
| 无线检查连不上 | 设备解锁；核对当前 IP、Remote Pairing 端口、同一局域网与网络隔离 |
| Remote Pairing 格式不匹配 | 使用包含 UDID、identifier、private_key、public_key 的本设备 Remote Pairing；Lockdown 是另一种格式 |
| 电脑签名 Apple 登录失败 | 核对原签名 Apple ID、密码、2FA 与电脑 Anisette 出口；电脑端和 iPad 端分别认证 |
| 证书达到上限 | 软件停止签名；先在自己使用的签名软件中确认各证书用途，再按需要管理，不会自动撤销其他证书 |
| Team / Bundle ID / 描述文件设备不匹配 | 停止覆盖，核对原应用和原账号；换账号可能生成另一份应用 |
| 安装回执缺失或传输中断 | 查询已安装版本；缺少回执不能证明设备未执行安装 |
| 配对文件存在但未加载 | Pairing File Management → Remote Pairing → Set as Preferred，重开 LC |
| Pairing Verified，但 Socket is not connected | 读取失败 URL；本次是 jkcoxson 的 provisioning WebSocket，检查该域名代理路径 |
| HTTP -1 / GetHeadersError / -45061 | 读取业务错误文字，必要时重新生成 Anisette 状态；`-1` 不一定是网络断开 |
| SideStore Anisette HTTP 502 | 核对远程服务状态，选择当前可用来源；回环设置不能修复服务端网关 |
| 提示 Apple 账户密码不正确 | 核对当前签名账号与正确账户密码，完成 2FA；本次最后成功包含密码修正 |
| 无线更新后剪贴板不传输 | 独立检查剪贴板服务；本次 SyncClipboard 崩溃，重启后恢复，与安装残留进程无关 |

小火箭 / Loon 设备通道配置和互联网代理各有用途。VPN 图标、配对文件已导入、信息接口 200，都不能单独证明最终续签成功。先确定失败阶段，再改相关设置。
