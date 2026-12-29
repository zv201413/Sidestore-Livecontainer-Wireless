# 验证记录与来源

## 2026-12-29 的真实设备结果

- Ubuntu 电脑用基于 `nab138/isideload` 的修改版 `isidecli` 签名，Anisette 来源为 `ani.iloader.app`。
- Python 3.13.14 / pymobiledevice3 11.12.0，使用本设备 Remote Pairing 文件，通过用户态 RSD 隧道无线执行 `Upgrade`。
- 实际安装回执：签名身份与设备描述文件匹配，`installed=true`，LiveContainer **3.8.11 → 3.8.18**。
- 原 Documents 目录项存在，备份的 **8/8** 份配置文件仍在；数据容器路径有变化，未证明全部应用数据或凭据完全不变。
- 用户确认升级后的 LC 能打开，Remote Pairing 设置 Preferred 后 Health Check 为 Verified。
- jkcoxson `/v3/provisioning_session` 出现 `NSPOSIXErrorDomain 57`，小火箭 DOMAIN 规则改为可用代理后继续处理 Apple 密码提示。
- 用户核对电脑签名使用的账号密码并重试，明确反馈「这次终于好了」，随后授权整理教程和提供编译工具下载。

## 本仓库新软件的验证边界

电脑助手新增首次无线安装与覆盖更新两种模式、自动查询原应用身份、Bonjour 端口发现和简化界面。离线验证覆盖首次安装不覆盖已有应用、覆盖更新仍先备份、无法确定应用或团队时停止，以及连接后设备标识核对。新增流程尚未执行真实设备安装；这与下方早期实际安装回执分别记录。

Linux 试用版的源码提交为 `43f11790a8bd2d2ade67ea54846c2f17ab559411`，[GitHub 构建](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/actions/runs/52552760054) 已通过 31 项离线测试、源码界面检查、签名工具编译、打包后界面与内置签名器启动检查。下载包在本机另行通过 SHA256 校验、界面启动和签名器版本检查。[公开试用下载](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/tag/desktop-preview-20261229) 的新流程仍待设备实测。

原签名工具写死了本机任务路径。本仓库改成输入参数和独立输出目录，增加 Tk 图形界面与统一任务流程。GitHub 构建记录、测试日志和 SHA256SUMS 可追溯发布的软件。

自动验证包含：真实 CMS 格式的离线描述文件、错误 Bundle ID / Team / UDID / application-identifier、过期描述文件、错误配对格式、check-only 不连接设备、私人回执权限、隧道失败后的清理，以及各平台源码 / 发布 GUI 与内置签名器启动。测试使用临时生成的假证书和假设备标识，不涉及真实账号或设备。

新图形发布版尚未重复执行真实设备安装，iPad 后台、锁屏和定时续签也没有本轮回执。原安装事实与新版本离线检查分别记录，不能把构建通过称作端到端设备实测。

## 上游来源

- [isideload / isidecli](https://github.com/nab138/isideload)，基线提交 `29395333e5142c28032e1edeeaafa3913bf68350`。
- [iLoader](https://github.com/nab138/iloader)。
- [LiveContainer 官方一体包安装](https://livecontainer.github.io/zh-CN/docs/installation/lc_sidestore)。
- [LiveContainer Releases](https://github.com/LiveContainer/LiveContainer/releases)。
- [SideStore](https://github.com/SideStore/SideStore)。
- [pymobiledevice3](https://github.com/doronz88/pymobiledevice3)。

公开仓库不包含真实 Apple 账户密码、签名证书私钥、设备配对文件、Anisette 状态、带凭据的日志或已签名 IPA。
