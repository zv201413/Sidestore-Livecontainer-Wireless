# 第三方来源与许可证

## isideload / isidecli

来源：https://github.com/nab138/isideload

基线：`29395333e5142c28032e1edeeaafa3913bf68350`，本机保留的基线归档用于生成修改补丁。源码副本在 `vendor/isideload/`，上游 MIT 许可证和 Copyright (c) 2026 nab138 原样保留。

修改包括：命令行显式输出路径、按所选账号显式读取本机 iLoader keyring、按 EXPECTED_TEAM_ID 选择原团队、可覆盖的 Anisette 客户端字段、保留 iLoader 证书存储及 machine name、证书上限时停止，以及 `auth login --verify-only` 验证账号与开发者会话而不替换现有会话凭据。源码差异在 `patches/isideload-lc-public.patch`。

发布工具从本仓库源码在 GitHub Actions 重新构建。当前签名工具版本为 `isidecli 0.2.0-lc.2`。

在上述基线上移植了 [iLoader 2.4.9](https://github.com/nab138/iloader/releases/tag/v2.4.9) 所用的 [isideload 1.0.4 的 GrandSlam 请求头改动](https://github.com/nab138/isideload/blob/c9509ae8cbd2e06dc79b5884503463882721faf4/isideload/src/auth/grandslam.rs)。所有 GrandSlam 请求采用该库的应用名、Bundle ID 和 `X-Apple-I-SRL-NO` 默认值，保留它生成的 `cpd.capp`。参考 [isideload PR #41](https://github.com/nab138/isideload/pull/41) 修正重新同步后的数据复用，让密码证明使用与成功的初始请求相同的认证数据。对应修改与测试均包含在上述补丁中。

自定义 Anisette 服务使用其提供的客户端信息；默认服务保留内置配置，并兼容显式 `ANISETTE_CLIENT_INFO` / `ANISETTE_USER_AGENT` 覆盖。助手仅读取本机 iLoader 设置中的服务器地址，账号密码由自身的系统凭据存储管理。

GrandSlam 请求头按 [SideSign 的兼容性说明](https://github.com/LiveContainer/SideSign/blob/main/Sources/Constants.swift#L131) 将客户端描述中的 `<macOS;…>` 写成 `<Mac OS X;…>`，其他字段保持不变。桌面签名工具仅对返回 HTTP 503 的初始登录请求增加了有限重试。

## Python 运行依赖

无线后端使用 [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) 11.12.0（GPL-3.0），其用户态通道使用 pmd-pytcp / pmd-net-addr 等依赖，桌面界面使用 Python / Tcl / Tk。完整依赖由构建流程安装，PyInstaller 收集运行依赖；依赖的版权与许可证保留各自条款。

本仓库自行编写的桌面和无线脚本按 GPL-3.0 发布，见 `COPYING`；根目录 `LICENSE` 保留签名工具上游的 MIT 许可。发布包内同时附带本说明、GPL-3.0 文本和依赖许可证清单。

## 设备端官方路线参考

教程引用 [SideInstaller by FrizzleM & Cyberfilo](https://github.com/FrizzleM/SideInstaller) 和 [siboot](https://github.com/FrizzleM/siboot) 的设备端安装流程及公开兼容条件，下载入口指向官方来源。电脑助手的端口发现、首次安装与覆盖更新分流由本仓库使用 pymobiledevice3 独立实现，没有复制 SideInstaller / siboot 的源码、界面资源或安装包。SideInstaller 的源码与官方发布包遵循其自定义许可证，详见 [官方许可](https://github.com/FrizzleM/SideInstaller/blob/main/LICENSE.md)。

PyInstaller 按其许可证及打包例外用于生成桌面包。本项目不重新分发 LiveContainer IPA，也不提供 Apple 账号、证书或配对文件；IPA 从官方来源下载。

## 三种使用方案的资料来源

新增教程参考 [LiveContainer](https://github.com/LiveContainer/LiveContainer)、[LiveContainer-Ultimate](https://github.com/123huaiyy/LiveContainer-Ultimate)、[SideKite](https://github.com/zhosix/sidekite) 和 [SideKite Pair](https://github.com/zhosix/sidekitepair) 的官方项目说明与发布页面。下载链接指向各项目来源，不包含其 IPA 或已签名包。

[ldprobe](https://github.com/zhosix/ldprobe) 的公开 PoC 按 AGPL-3.0 发布。本仓库只引用其技术说明和已公布的支持条件，没有集成 PoC 代码、SideKite 本体或免 VPN 设备连接实现。SideKite 本体未在其公开仓库提供源码。
