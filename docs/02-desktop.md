# 电脑助手：一键签名与无线安装

LC Wireless 把设备检查、电脑签名、无线连接和安装放在一个窗口。支持覆盖更新，也支持设备已有 Remote Pairing、但尚无目标应用时的首次无线安装。

## 下载与打开

从 [全平台正式版下载页](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/tag/v1.3.0) 选择完整客户端和对应的 `SHA256SUMS-平台.txt`，无需登录 GitHub。四个平台由同一版本源码构建，包含相同的一键安装界面。

### 安装版

安装版和便携版包含相同客户端，选择一种即可。安装版使用 `SHA256SUMS-installers-平台.txt` 校验，便携版继续使用原来的 `SHA256SUMS-平台.txt`。

| 系统 | 安装包 | 安装与打开 |
| --- | --- | --- |
| Windows x86_64 | [Setup.exe](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-windows-x86_64-setup.exe) | 双击并按向导安装，从开始菜单或桌面快捷方式打开 |
| macOS Apple Silicon | [ARM DMG](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-arm64.dmg) | 打开镜像，将 LCWireless.app 拖入“应用程序”，弹出镜像后从“应用程序”打开 |
| macOS Intel | [Intel DMG](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-x86_64.dmg) | 同上，选择 Intel 包 |
| Ubuntu 24.04+／兼容 Debian x86_64 | [.deb](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-linux-x86_64.deb) | 用软件安装器打开，或执行下面的终端命令；安装后从应用菜单打开 LC Wireless |

Linux 要求 glibc 2.39 或以上。在下载目录执行：

```bash
sudo apt install ./LCWireless-linux-x86_64.deb
```

Windows 安装到当前用户的应用目录，支持开始菜单、桌面快捷方式和卸载。卸载时，在系统“设置 → 应用”中找到 LC Wireless。Linux 使用 `sudo apt remove lc-wireless`；macOS 将“应用程序”中的 LCWireless.app 移到废纸篓。安装包卸载不会删除用户目录中的配对文件、设置和任务结果。

macOS 包未经 Developer ID 公证；Windows 安装包未做发布者代码签名，系统出现针对本应用的打开提示时按系统流程处理。

### 便携版

| 系统 | 软件包 | 打开方式 |
| --- | --- | --- |
| Linux x86_64 | [下载完整包](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-linux-x86_64.zip) | 解压后运行 LCWireless/LCWireless |
| Windows x86_64 | [下载完整包](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-windows-x86_64.zip) | 解压后双击 LCWireless/LCWireless.exe |
| macOS Apple Silicon | [下载 ARM 包](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-arm64.zip) | 解压后打开 LCWireless.app |
| macOS Intel | [下载 Intel 包](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/download/v1.3.0/LCWireless-macos-x86_64.zip) | 同上，使用 Intel 包 |

保留完整文件夹或 .app。运行依赖、后台程序和签名工具已包含，无需自己编译 Rust 或配置 Python。macOS 包未经 Developer ID 公证；按系统「隐私与安全性」提供的针对本应用的打开操作处理。

四个平台统一使用 ZIP。Windows 右键「全部解压缩」，macOS 双击解压，Linux 右键「提取到此处」。Linux 若提示没有执行权限，可在文件属性中允许作为程序执行，或在解压目录的上一级运行 `chmod +x LCWireless/LCWireless`，再运行 `./LCWireless/LCWireless`。

正式版通过各平台的源码测试、编译、打包和启动检查；真实设备上的签名、首次安装与覆盖更新仍需验证。

当前发布附件由 `main` 的成功构建更新：[当前源码](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/tree/main) · [全平台构建与发布记录](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/actions/workflows/build.yml)。

Linux 校验：`sha256sum --ignore-missing -c SHA256SUMS-linux-x86_64.txt`。macOS 使用 `shasum -a 256`，Windows PowerShell 使用 `Get-FileHash -Algorithm SHA256`，与对应清单比较。

## 准备

- 本设备有效的 Remote Pairing 文件；也接受含 Remote Pairing 字段的 iLoader 导出文件。单独 Lockdown 文件目前不能用于此助手。
- 电脑和设备网络互通，设备保持解锁，核对设备当前 Wi-Fi 地址。
- IPA 文件或下载直链（也可使用内置官方预设），自己的 Apple ID、账户密码和双重验证设备。
- 覆盖更新时沿用原签名账号，先导出重要应用数据。

没有配对文件时先按 [配对准备](01-prepare.md) 操作；本助手不负责设备端免电脑自配对。

**SideKite 尚未安装且没有配对文件时，先用 iLoader 经 USB 安装，或先生成 Remote Pairing。**当前助手的“首次无线安装”要求配对已经准备好，不能用“SideKite（最新版）”入口直接创建初始配对。iLoader 通过 USB 连接并信任电脑后，可导入官方 IPA 签名安装；后续导出有效 Remote Pairing 才能用于助手。具体步骤见[无配对文件时的首次安装选择](01-prepare.md#sidekite-首次安装没有配对文件时怎么选)。

## 分栏界面与保存账号

左侧为 Apple ID 与管理入口，右侧为设备连接、安装应用和任务日志。最大化后内容区随窗口展开，保留正常页边距；账号、配对和设备地址输入框保持合理宽度。高级选项在独立窗口中打开，主界面保留主要操作。

1. 在左侧填写 Apple ID 与账户密码，点击 **保存账号与密码**。
   密码默认隐藏；勾选标题右侧的 **显示密码** 可查看当前输入，取消勾选后恢复隐藏。
   两个输入框支持 **Ctrl+A** 全选；密码框获得焦点时自动全选，可直接输入或粘贴新密码。修改后重新保存，才能更新系统凭据存储中的密码。
2. 在已保存的账号列表中选择账号，软件将账号与密码载入输入框；也可以直接输入新的账号与密码。
3. 点击 **登录**，软件立即联系 Apple 验证账号和开发者会话。左侧显示 **登录中…**、**需要验证码**、**登录成功**或**登录失败**；需要验证码时，在窗口底部输入并点击 **发送**，失败原因见日志。登录不要求 IPA、配对文件或设备地址，也不会签名或安装应用。
4. 修改账号、密码或 Anisette 服务地址后，登录状态恢复为 **未登录**，需要重新验证。签名安装会建立所需认证会话，可能再次要求验证码。
5. **删除**移除选中账号及保存的密码。保存与选择账号只管理凭据，不代表 Apple 认证成功。

检查无线连接与安装均保留密码输入。选择“SideKite（最新版）”等官方预设后，不需要再手动选择 IPA；缺少必填内容时，弹窗明确列出字段，例如“请填写或选择：账户密码。”

登录日志会显示签名工具版本。当前版本为 `isidecli 0.2.0-lc.2`，包含 [iLoader 2.4.9](https://github.com/nab138/iloader/releases/tag/v2.4.9) 所用的 GrandSlam 请求头修复。如果仍收到 `-20970`，请按[失败阶段排查](04-troubleshooting.md)。首次请求失败时还没有校验密码。

如果首次登录请求返回 **HTTP 503**，助手会等待后重试初始请求，最多两次。若仍失败，请按 [GrandSlam 503 排查步骤](04-troubleshooting.md#apple-初始登录请求返回-http-503) 检查网络、代理和 Anisette 客户端信息。

账号列表与夜间模式记录在用户目录的 `LCWireless/ui-settings.json`。密码通过系统凭据存储保存：Windows 凭据管理器、macOS 钥匙串或 Linux Secret Service。设置文件不写入密码；系统凭据存储不可用或被锁定时，软件会提示解锁后重试。凭据属于当前电脑，复制便携 ZIP 不会同时迁移密码。

### Anisette 服务器与 iLoader 自定义配置

在 **高级选项 → Anisette 服务器** 查看或修改认证服务。助手优先使用自己已保存的地址；首次启动尚未保存时，读取本机 iLoader 的 `anisetteServer3-1` 设置，例如 `http://127.0.0.1:12336`，没有有效设置时使用 `ani.iloader.app`。登录、安装或正常退出时保存当前地址。

使用自定义服务器时，助手采用该服务器 `/v3/client_info` 返回的客户端信息，不再强制覆盖。这样才能复用 iLoader 自定义服务中的认证兼容配置。`127.0.0.1` 指当前电脑，需要该电脑上的服务正在运行；换电脑后在高级选项中选择可用服务。修改地址后重新点击登录，设备连接绿灯不能代替 Apple 认证结果。

## 一次点击完成电脑端流程

1. 选择 **覆盖更新已有 SideStore+LC / SideStore / SideKite**，或 **首次无线安装（已有配对文件）**。
2. 选择 IPA 版本，或导入本地 IPA／输入下载直链；选择 Remote Pairing 文件，填写设备 Wi-Fi 地址、Apple ID 和密码。
3. 点击 **签名并无线安装**，阅读并确认提示。
4. 软件先检查无线设备。覆盖更新会读取原应用标识与签名团队；首次安装会从签名结果取得标识与团队。随后执行签名、身份校验、无线安装和版本核验。
5. 出现双重验证时，在窗口下方输入验证码，点击 **发送**。需要其他认证指令时，按日志输入。

「检查无线连接 / 读取原应用」按钮用于单独检查，并非安装前必须再点一次。首次安装若发现已有目标应用会停止；覆盖更新若没有原应用、签名身份不匹配，或存在多份目标应用无法确定目标，也会停止。

### IPA 选择与手动输入

窗口提供六个入口：**SideStore（稳定版）**、**SideStore（Nightly）**、**LiveContainer + SideStore（稳定版）**、**LiveContainer + SideStore（Nightly）**、**SideKite（最新版）**、**导入 IPA**。按钮按应用分为三列、两行，选中版本使用蓝色突出。

选择官方版本后，软件自动选用对应官方来源；点击 **查看来源**才展开路径／下载地址，点击安装后由后台下载并检查 IPA 格式。SideStore 和 LC 的稳定版指向最新正式发布，Nightly 指向最新 Nightly。SideKite 选用 [官方最新发布入口](https://github.com/zhosix/sidekite/releases/latest)，每次安装时通过 GitHub API 查询该发布的 IPA 附件，再下载实际安装包；因此这一预设入口不需要以 `.ipa` 结尾。版本号与附件名称写入日志，不固定版本或文件名。SideKite 要求 iOS 17 或以上，后续版本的系统条件以官方说明为准。下载会保存在本次任务的结果目录。独立 SideStore 会检查设备上的 SideStore，LC 一体包会检查 LiveContainer，SideKite 会检查 SideKite。

如果最新发布没有 IPA、提供多个 IPA 无法自动确定，或 GitHub API 查询失败，软件会停止并提示重试；也可手动填写官方 IPA 下载直链。查询失败不会回退到旧版本。

**导入 IPA** 打开本地文件选择器；也可以直接在输入框填写本地 IPA 的完整路径或 HTTP(S) 下载直链。修改为自定义内容后会选中“导入 IPA”；取消文件选择保留原内容。下载链接必须返回 IPA 文件，不能填写 GitHub 发布页面。下载中断或格式无效时停止安装，可查看日志后重试。

切换 LC、SideStore 与 SideKite 时会清空先前读取的 Bundle ID 和 Team ID，避免沿用另一应用的目标身份。安装过程中 IPA 选择和输入暂时锁定，任务结束后恢复。

### 夜间模式与连接信号灯

窗口右上角的 **夜间模式** 可随时切换，输入框、按钮与日志区一起调整，并记住上次选择。

**签名并无线安装** 使用蓝色主按钮、白色粗体文字，方便在两种主题下找到安装入口。

设备连接区的信号灯在 **检查无线连接** 成功读取设备后显示绿色；尚未检查、检查中、任务失败、取消或连接信息变更时显示红色，并附有状态文字。修改设备地址、配对文件或端口后，需要重新检查。绿灯表示本次连接检查成功，不代表签名、安装或设备端续签已经完成。

### 粘贴、导出或复制 XML 配对文件

**Remote Pairing 文件**右侧的 **选择 / 管理 ▾** 菜单集中提供 **选择配对文件…**、**粘贴 XML…**、**导出 XML…** 和 **复制 XML**。

已有 XML 文本时，在菜单中点击 **粘贴 XML…**，直接粘贴完整内容，或点击 **从剪贴板粘贴**，再点 **保存并使用**。剪贴板已有 XML 时，弹窗会自动填入。软件会验证配对字段，自动保存到“备份与结果目录”下的 `pairing/`，并选用新文件，无需自己新建文件。格式无效时会在弹窗提示，原配对文件选择保持不变；取消不会保存。粘贴弹窗同样支持夜间模式。

可以填写不超过 40 个字符的单行 **配对备注**。保存后，主界面显示备注，菜单中的“已保存的 XML”列出备注与文件名，并标记当前使用的记录。下次打开恢复上次选择的有效文件；文件失效时需重新选择或粘贴。菜单也会发现旧版本在当前结果目录的 `pairing/` 中保存的有效 `RemotePairing-*.xml`。选择另一条记录后，重新检查设备连接。

选择有效的 **Remote Pairing 文件** 后，在菜单中点击 **导出 XML…** 保存为 `.xml` 或 `.plist`，保存成功后软件自动选用新文件；原文件保留。也可点击 **复制 XML**，将完整内容粘贴到文本编辑器并保存为 UTF-8 文件。无需连接设备或填写 Apple 账号。

XML 是同一配对记录的文本 plist，保留全部字段和密钥数据，支持从二进制 plist 导出，也支持已有 XML plist。导出的文件可替代原文件用于本助手；其他应用需支持 Remote Pairing XML plist。它不能生成或替代传统 Classic／Lockdown 记录。XML 与原配对文件一样包含配对密钥，请保存在自己的设备上。

## 高级选项

| 项目 | 默认处理 | 何时手动填写 |
| --- | --- | --- |
| Bundle ID | 覆盖更新从原应用读取；首次安装从签名结果读取 | 设备有多份 LC，要选择原应用 |
| Team ID | 覆盖更新从原应用读取；首次安装由签名账号确定 | 原团队无法读取，或需要指定团队 |
| 配对端口 | 0 表示通过 Bonjour 自动查找，找不到时尝试 49152 | 网络不支持 Bonjour，或自动连接失败时，填写设备页面显示的实际端口 |
| Anisette 服务器 | 已保存的地址 → 本机 iLoader 配置 → ani.iloader.app | 电脑认证连接失败，需要换可用来源 |
| 备份与结果目录 | ~/LCWireless | 想修改保存位置 |

指定端口后不会自动改用其他端口。自动发现仅使用所填设备 IP 对应的服务，连接后会核对设备标识。

## 安装结果与设备端收尾

每次任务保存签名后的 LiveContainer.app、SideStore.app、SideKite.app 或 Application.app，以及 installation-receipt.json。使用下载链接时也保存原始 input.ipa。覆盖更新另保存 config-backup/manifest.json；首次安装没有原应用配置备份。自动备份仅包含小型配置文件，不能代替完整应用数据备份。

安装完成后，在设备上按提示信任应用、核对配对文件并登录独立或内置 SideStore；手动 Refresh，确认有效期延长。电脑端“一步完成”不代替这些设备端首次设置。

安装失败或取消时，先检查设备当前版本和回执，再决定是否重试。不要先卸载原 LC。

## 源码运行

源码运行见 [命令行教程](05-cli.md)。使用 uv 可运行 `bash start.sh`，签名工具从对应 Actions artifact 取得；源码启动不编译 Rust。
