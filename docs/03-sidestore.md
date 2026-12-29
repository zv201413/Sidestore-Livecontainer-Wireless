# 内置 SideStore 登录与设备端续签

安装后的修复分成配对、远程认证连接和 Apple 登录三步。先检查当前状态，已经通过的步骤无需反复重置。

## Pairing 没有加载

升级后如果显示未找到配对文件，但文件仍在：

1. 内置 SideStore → **Settings → Pairing File Management**。
2. 长按 **Remote Pairing File** 卡片，选择 **Set as Preferred**。
3. 从后台彻底关闭 LC，再重新打开。
4. 保持所用回环 VPN 配置开启，进入 **Health Check**，确认 Pairing 为 **Verified**。

本次两份配对文件都还在且设备标识一致，缺少的是活动 / 首选协议选择；设置 Preferred 后用户确认 Verified。不要看到未加载就先删除配对文件。

## jkcoxson 的远程连接

电脑签名使用 `ani.iloader.app`，iPad 内置 SideStore 可以独立选择当前正常的远程来源。这里的服务器提供 Apple 认证所需的 Anisette 数据，签名证书仍由 Apple 签发。

本次 jkcoxson 出现 `Socket is not connected`，日志失败地址是：

```text
https://mac-ani.jkcoxson.com/v3/provisioning_session
```

这是 WebSocket 注册通道；普通 `/v3/client_info` 返回 200 不能证明该通道和 Apple 登录正常。

用户使用小火箭（Shadowrocket）时，实际采取的规则为：

```text
DOMAIN,mac-ani.jkcoxson.com,PROXY
```

界面操作：配置 → 当前配置 → 规则 → 添加规则，类型选 **DOMAIN**，域名填 `mac-ani.jkcoxson.com`，策略选 **当前能正常上网的代理节点或代理组**。策略可能显示具体节点名。保存、重新连接小火箭，再彻底关闭并重开 LC。

本次为该域名选了代理；不要把整个局域网和设备回环地址也一并送进代理。小火箭 / Loon 的设备回环配置属于另一条通道，仍需保留。其他网络可以选择实测能完成登录和续签的来源与路径，jkcoxson 不是永久必选项。

## Apple 账号和密码

在内置 SideStore 登录 **电脑签名时使用的同一个自己的 Apple ID**。如果提示正确密码，核对账号是否一致、键盘是否多输入空格、密码是否是该账号当前的正确密码，并完成双重验证。

本次代理规则已正确后，错误变成密码提示；用户核对电脑签名使用的账号密码并重试，明确确认成功。不能把这一步的结果全部归因于换服务器。

## 旧 Anisette 状态被拒绝

出现 `-45061`、`adi_pb is not modern-profile state`、`reprovision required`，说明服务器拒绝已有注册状态。仅改 Client Info / User Agent 不能把旧状态转换成新格式。

按当前版本退出账号 / 重置 Anisette 的 UI，**取消保留旧 Anisette data**，保留签名证书和已经正确的配对文件，重新登录生成状态。服务器自动轮换先关闭，固定本次测试的来源。正常工作的配置无需为了符合旧截图强行重置。

2026-12-29 当时 `ani.sidestore.app` / `.io` 返回 502，而 jkcoxson 普通信息接口可达。这是当时的探测记录，不代表这些服务今天永远不可用。

## 验证续签

Pairing Verified、Apple 登录成功后，手动 Refresh 一个应用，核对到期时间或剩余天数延长。免费开发者签名通常约 7 天。定时、锁屏、后台自动续签需要独立测试，本轮没有对应回执。
