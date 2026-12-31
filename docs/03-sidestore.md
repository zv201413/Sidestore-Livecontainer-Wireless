# SideStore 配对、登录与续签

安装或覆盖更新完成后，在 iPhone / iPad 上继续以下步骤。若使用过电脑签名，电脑端登录不会自动登录内置 SideStore。

需要完整的 Anisette、客户端字段、小火箭和 LC 证书设置时，查看 [LC 3.8.18 详细设置](10-LC%203.8.18%20设置整理.md)。

## 1. 选择配对文件

1. 打开 LC，进入内置 SideStore → **Settings → Pairing File Management**。
2. 选择自己设备的 Remote Pairing 文件；已有文件时，长按 **Remote Pairing File** 卡片，选择 **Set as Preferred**。
3. 按当前版本要求开启设备通道所需的回环 VPN，再彻底关闭并重新打开 LC。
4. 进入 **Health Check**，确认 Pairing 显示 **Verified**。

文件仍在但未加载时，先选择首选文件，无需先删除。没有文件的用户按 [准备指南](01-prepare.md) 完成配对。

## 2. 登录原签名账号

在内置 SideStore 登录 **原来安装这份 LC 的自己的 Apple ID**，输入该账号当前的账户密码，并完成双重验证。

Anisette 服务器选择当前能够正常登录的来源；如果使用远程服务器，关闭 **On-Device Anisette** 并按提示重启。排错时关闭服务器自动轮换，固定一个来源测试。jkcoxson 是可选来源之一，无需强制更改已经正常工作的设置。

## 3. 手动验证续签

登录成功后，手动 **Refresh** 一个应用，查看到期时间或剩余天数是否延长。免费账号签名通常约 7 天，之后需要定期续签。

Pairing Verified 和登录成功只是前面的步骤，确认有效期延长后才说明这次续签成功。后台、锁屏或定时续签需在自己的设备上另行验证。

若要比较 Ultimate，或先安装 SideKite 再决定是否改用独立 LC，查看 [三种使用方案](09-install-and-renewal-options.md)。

## jkcoxson 连接失败

如果 Pairing 已 Verified，但登录报 **Socket is not connected**，先查看日志中的失败地址。对于 mac-ani.jkcoxson.com 的连接错误，可以在小火箭（Shadowrocket）中添加域名规则：

1. 配置 → 当前配置 → 规则 → 添加规则。
2. 类型选择 **DOMAIN**，域名填写 **mac-ani.jkcoxson.com**。
3. 策略选择 **当前能正常上网的代理节点或代理组**，例如正在使用的节点名称。
4. 保存并重新连接小火箭，再彻底关闭、重开 LC，重试登录。

规则示例中的 PROXY 要替换为自己配置里可用的代理策略：

    DOMAIN,mac-ani.jkcoxson.com,PROXY

只为该域名设置策略；设备的局域网地址保持直连，SideStore 所需回环规则继续保留。若直连已能正常登录，可沿用原设置。

## 其他常见错误

- **密码不正确**：核对原签名账号、当前账户密码和输入中的空格，再完成双重验证。
- **-45061 / reprovision required / adi_pb 状态错误**：按当前版本的退出账号或重置 Anisette 操作重新生成认证状态；取消保留旧 Anisette data，保留正确的配对文件和所需签名证书。
- **服务器返回 502**：选择当前可用的远程来源，或等待该服务恢复。

更多错误见 [按失败阶段排查](04-troubleshooting.md)。
