# 按失败阶段排查

| 发生位置 / 错误 | 先处理什么 |
| --- | --- |
| 电脑软件找不到签名工具 | 下载完整桌面压缩包，保留整个目录；源码运行需另外下载 Release 签名工具 |
| 无线检查连不上 | 设备解锁；核对当前 IP、Remote Pairing 端口、同一局域网与网络隔离 |
| Remote Pairing 格式不匹配 | 使用包含 UDID、identifier、private_key、public_key 的本设备 Remote Pairing；Lockdown 是另一种格式 |
| `Failed to send initial login request` 和 HTTP 503 | [检查 GrandSlam 初始请求](#apple-初始登录请求返回-http-503)。首次请求失败时尚未校验密码 |
| 首次登录请求返回 `-20970` | 尚未校验密码。核对 Apple ID 是否完整，确认登录日志显示 `isidecli 0.2.0-lc.2` 或更新版本。旧版请完整解压到新目录后启动 |
| 密码证明、双重验证后重新登录或开发者会话返回 `-20970` | 记录具体阶段、错误码和签名工具版本。仅凭该错误码无法确定原因。不要发送账号、密码、验证码或完整认证日志 |
| 电脑签名 Apple 登录失败 | 核对原签名 Apple ID、密码、2FA 与电脑 Anisette 出口；电脑端和 iPad 端分别认证 |
| 证书达到上限 | 软件停止签名；先在自己使用的签名软件中确认各证书用途，再按需要管理，不会自动撤销其他证书 |
| Team / Bundle ID / 描述文件设备不匹配 | 停止覆盖，核对原应用和原账号；换账号可能生成另一份应用 |
| 安装回执缺失或传输中断 | 查询已安装版本；缺少回执不能证明设备未执行安装 |
| 配对文件存在但未加载 | Pairing File Management → Remote Pairing → Set as Preferred，重开 LC |
| Pairing Verified，但 Socket is not connected | 读取失败 URL；若为 Anisette provisioning WebSocket，检查该服务器连接路径 |
| HTTP -1 / GetHeadersError / -45061 | 读取业务错误文字，必要时重新生成 Anisette 状态；`-1` 不一定是网络断开 |
| SideStore Anisette HTTP 502 | 核对远程服务状态，选择当前可用来源；回环设置不能修复服务端网关 |
| 提示 Apple 账户密码不正确 | 核对当前签名账号与正确账户密码，完成 2FA |

小火箭 / Loon 设备通道配置和互联网代理各有用途。VPN 图标、配对文件已导入、信息接口 200，都不能单独证明最终续签成功。先确定失败阶段，再改相关设置。

## Apple 初始登录请求返回 HTTP 503

如果日志先出现 `Server says anisette not provisioned` 和 `Resetting anisette state`，随后在 `gsa.apple.com/grandslam/GsService2` 收到 503，说明助手已经自动重新配置 Anisette 并进入 Apple 登录阶段。此时无需反复清除 Anisette 数据。仅凭 503 无法判断账号或密码是否正确。

1. 等助手完成重试。初始请求遇到 503 默认分别等待 2 秒和 4 秒，最多重试两次。服务端要求更长时间时，助手按指示等待最多 15 秒。超过 15 秒或无法确定等待时间时会停止自动重试。
2. 若仍失败，稍后单独点击 **登录**。可以在可信网络下复测，检查电脑代理能否正常访问 `gsa.apple.com`。这一步无需连接设备或安装 IPA。
3. 在 **高级选项 → 电脑 Anisette 服务器** 核对所选服务。部分服务返回的 Client Info 使用 `<macOS;…>`，可能触发 [GrandSlam 兼容问题](https://github.com/LiveContainer/SideSign/blob/main/Sources/Constants.swift#L131)。更新后的签名工具发送请求时会把该字段写成 `<Mac OS X;…>`，保留原型号、系统版本、构建号和 User Agent。源码运行时也要更新签名工具。
