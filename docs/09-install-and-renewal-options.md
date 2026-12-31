# LiveContainer 安装与续签：三种方案

资料核对日期：**2026-12-30**。

本指南并列介绍三种使用方式：**官方 LC 3.8.18＋SideStore 一体包、Ultimate 三合一、SideKite＋LC**。SideKite 路线可以先保留原 LC 一体包进行演示，再按需选择独立 LC。三条路线都可以围绕 LC 运行容器应用；签名、续签和 JIT 的负责工具有所不同。

先按需要选择方案，再看对应步骤。电脑无线安装助手与官方设备端安装流程见 [无线安装入口](12-wireless-install.md)，本指南聚焦安装选择、设备端设置和续签。

## 一、先选方案

| 对比                 | A：官方 LC 3.8.18＋SideStore            | B：Ultimate 三合一                  | C：SideKite＋LC                                         |
| -------------------- | --------------------------------------- | ----------------------------------- | ------------------------------------------------------- |
| 适合的需求           | 沿用官方一体包和现有设置                | 一个包集中提供 LC、SideStore 与 JIT | 优先测试免外置 VPN 的签名续签                           |
| 容器应用由谁运行     | LC                                      | LC                                  | 独立 LC                                                 |
| LC 本体由谁续签      | 内置 SideStore                          | 内置 SideStore                      | 正式切换后由 SideKite；保留原环境演示时继续用 SideStore |
| JIT                  | 按 LC 官方指南另行配置                  | 内置 StikDebug／StikJIT             | SideKite 提供 JIT 功能；与 LC 客体的配合需实测          |
| 宿主应用数量         | 1 个                                    | 1 个                                | 至少 2 个：SideKite 和 LC                               |
| 免小火箭、免其他 VPN | 按对应 SideStore 版本的设备连接条件配置 | README 有条件宣称支持               | 官方明确宣称支持，受系统、网络和配对条件限制            |

容器内应用不逐个占用免费账号的系统侧载应用名额。SideKite 自己及通过它独立侧载到系统的应用，仍受 Apple 相应限制。**SideKite＋LC 通常占两个应用名额**；LC 是否内置 SideStore 不改变其作为一个宿主应用的计数。免费账号通常最多同时侧载三个应用，App ID 数量是另一项限制，安装时还需核对。免费 Apple ID 签名通常约 **7 天**，自动续签是到期前再次签名，不是获得永久签名。

## 二、共同准备

1. 在 LC 导出重要客体应用数据，保存自己设备的配对文件。
2. 更新现有 LC 时核对原签名 Apple ID、应用标识和签名团队。首次安装按安装器提示完成开发者模式、开发者信任和设备配对。
3. 三种方案均需能够访问 Apple 签名服务；免 VPN 的设备连接能力不能代替 Apple 登录认证。
4. 先验证 **LC 本体手动续签**，再验证后台自动续签。配对 Verified、App 能打开或接口返回 200，都不能单独证明续签成功。

升级一体包、改用独立 LC、交给另一工具重签，是不同操作。现有数据是否保留应以实际应用身份和安装后核验为准。

## 三、方案 A：官方 LC 3.8.18＋SideStore 一体包

### 1. 下载与安装

- [官方 Nightly 发布页](https://github.com/LiveContainer/LiveContainer/releases/tag/nightly)
- [Nightly 一体包：LiveContainer+SideStore.ipa](https://github.com/LiveContainer/LiveContainer/releases/download/nightly/LiveContainer%2BSideStore.ipa)
- [官方安装指南](https://livecontainer.github.io/zh-CN/docs/installation/lc_sidestore)
- [LC 3.8.18＋SideStore 详细设置：Anisette、客户端字段、配对、登录与续签](10-LC%203.8.18%20设置整理.md)

**版本说明：**核对时官方稳定版 `latest` 指向 **3.8.0**，本文 LC **3.8.18** 来自 Nightly。Nightly 是滚动发布，后来下载的版本可能变化，安装前核对 IPA 版本。若需要以后回装准确的 3.8.18，应保存这一版本的原始 IPA。

已有可用的 SideStore 时，可导入一体包，使用原签名账号覆盖更新；需要询问扩展时，保留 LC 所需扩展。内置 SideStore 当前无法登录或安装时，按官方安装指南或原项目电脑安装教程处理。

### 2. 设备端设置

1. 内置 **SideStore → Settings → Pairing File Management**，选择本设备的配对文件。
2. 配对文件存在但未加载时，长按 **Remote Pairing File → Set as Preferred**，彻底关闭、重开 LC，检查 Pairing 是否变为 **Verified**。
3. 登录原签名 Apple ID，使用正确的当前账户密码并完成双重验证。电脑签名登录与内置 SideStore 登录分别进行。
4. 使用远程 Anisette 时，关闭 **On-Device Anisette** 并按提示重启；排错期间关闭 **Enable Auto Rotation**，固定一个来源。

选择当前能够正常登录的 Anisette 来源，jkcoxson Mac 是可选来源之一。详细菜单、客户端字段和小火箭配置见 [LC 3.8.18 设置整理](10-LC%203.8.18%20设置整理.md)，配对、登录与常见问题也可查看 [SideStore 设置指南](03-sidestore.md)。

### 3. 手动与自动续签

1. 在内置 **SideStore → 我的应用**刷新 LC 本体，确认成功记录和到期时间延长。
2. 成功后，打开 SideStore **后台自动刷新**，并打开系统 **后台 App 刷新**。
3. 保持该设备已验证可用的连接条件，观察后台刷新记录与有效期。

后台续签需要保持相应设备通道、网络和登录状态可用。先确认手动续签完成，再检查后台刷新结果。

## 四、方案 B：Ultimate 三合一

### 1. 下载与安装

这是 **123huaiyy 的社区整合版**，整合 LC、中文 SideStore 和 StikDebug／StikJIT。核对版本为 **v3.8.18.4-ultimate**。

- [v3.8.18.4 发布页与校验清单](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/tag/v3.8.18.4-ultimate)
- [纯净三合一 IPA](https://github.com/123huaiyy/LiveContainer-Ultimate/releases/download/v3.8.18.4-ultimate/LiveContainer-SideStore-3.8.18-Ultimate.ipa)

已有可用的 LC＋SideStore 时：

1. 导出重要数据和配对文件。
2. 在内置 SideStore 导入三合一 IPA，使用原签名账号更新。
3. 询问扩展时，选择 **Keep App Extensions／保留扩展**。
4. 打开后核对容器应用、数据和配对状态；首次刷新后，按 LC 设置提供的入口从内置 SideStore 同步签名证书。

这是项目说明支持的升级路径，安装后应核对数据与功能。初次安装仍需要先完成签名安装和配对准备。

### 2. 续签与 JIT

- **续签：**进入内置 SideStore，先手动刷新 LC 本体，再开启后台自动刷新。
- **JIT：**进入 LC **设置 → 性能与 JIT 中心**，按内置引擎说明核对配对、DDI 和目标应用。续签成功不能代替 JIT 验证。
- **后台保活：**可在 LC 设置中开启，作为后台测试的辅助条件；保活本身不是定时续签器。

### 3. 只用三合一、全部 VPN 关闭的测试

项目 README 写的是：**iOS／iPadOS 26.4 及以上，在直连可用时免回环续签，仍需有效配对文件**。现阶段按候选能力测试，不写成安装即成功。

1. 确认系统版本和三合一版本，连接正常可上网的 Wi-Fi。
2. 关闭全部 VPN 和按需自动连接。
3. **设置 → 性能与 JIT 中心**，关闭 **打开或刷新 SideStore 前检查回环**。
4. 直接进入内置 SideStore，刷新 LC 本体，确认全程 VPN 未连接且有效期延长。
5. 手动通过后，再测试后台自动刷新和到期时间。

关闭预检只跳过检查，不增加设备直连能力。当前 [#18 请求](https://github.com/123huaiyy/LiveContainer-Ultimate/issues/18)仍在询问能否整合 SideKite 作者的免回环技术；没有维护者确认已整合，不能把 SideKite 的技术结果当作 Ultimate 的结果。

手动续签成功后，开启内置 SideStore 的后台自动刷新和系统后台 App 刷新，再核对后台刷新记录及有效期。

## 五、方案 C：SideKite＋LC，先演示再按需切换

SideKite 提供签名、安装和续签功能，LC 负责运行容器应用。这条路线需要两个应用；SideKite 官方没有说明内置 LC 式容器。已有官方 LC＋SideStore 时，可以先保持它不变，只额外安装 SideKite。

### 1. 下载并安装 SideKite

- [SideKite 2.3.2 发布页](https://github.com/zhosix/sidekite/releases/tag/v2.3.2)
- [SideKite_2.3.2.ipa](https://github.com/zhosix/sidekite/releases/download/v2.3.2/SideKite_2.3.2.ipa)
- [官方网站](https://sidekite.zhosix.com/)

SideKite 本体要求 **iOS 17 或以上**，下载的是未签名 IPA，不能下载后直接打开就完成首次安装。

已有正常工作的内置 SideStore 时，直接在 **我的应用 → ＋** 导入 SideKite IPA，使用自己的 Apple ID 完成首次签名安装；现有 SideStore 设备通道可用时，这一步可以无线完成。其他情况按 SideKite 官方说明，使用已有签名工具或自己的证书和描述文件安装。首次安装完成后，才在 SideKite 内设置 Apple ID 签名。

**先安装 SideKite，不必立即改装 LC。**SideKite 是另一个应用，仅安装它不会替换原来的官方 LC＋SideStore。可以先保留现有一体包，完成 SideKite 的登录、配对和签名功能设置，再决定是否改用独立 LC。

**演示后要继续使用官方版，且没有数据线时，优先采用以下顺序：**

1. 保留现有官方 LC 3.8.18＋SideStore，保存原 IPA、重要应用数据和配对文件。
2. 用现有 SideStore 无线安装 SideKite。
3. 演示 SideKite 的界面、Apple ID 登录、设备配对或 IPA 签名导出；如需演示续签，先检查 SideKite 自身的续签功能。
4. 演示期间继续由原 SideStore 维护 LC，不让 SideKite 覆盖原 LC，也不把原 LC 加入 SideKite 的自动重签目标。
5. 演示结束后打开原 LC＋SideStore，确认仍正常并完成必要的刷新，再按需移除 SideKite。

这条演示路线不改装 LC，因此不依赖回装来恢复原环境。若要完整演示 SideKite 给 LC 安装或续签，需要另行确认覆盖与无线恢复能力；不能在缺少恢复入口的情况下承诺演示后一定能回装。

若需电脑安装已签名 IPA 或生成 Remote Pairing 文件，可参考 [SideKite Pair](https://github.com/zhosix/sidekitepair)。首次准备与日常免 VPN 续签分别判断。

### 自身没有出现在续签列表时：补做自身签名安装

SideStore 安装 SideKite 是首次启动入口；SideKite 能否管理自己的续签，还要查看 **Apple ID 与续签 → 续签应用**。应用已经安装，不代表它已纳入自身的签名任务与续签管理。

如果列表中没有 SideKite，可按应用当前说明补做：

1. 把通过 SideStore 安装的第一份称作 **SideKite 1**，在其中登录自己的 Apple ID 并准备设备连接。
2. 在 SideKite 1 中导入 SideKite 自身 IPA，用该 Apple ID 签名并安装；把这份自签安装结果称作 **SideKite 2**。
3. 打开 SideKite 2，核对账号、配对和安装状态，确认 **续签应用**中出现它自己。手动续签一次，检查有效期与结果。
4. 如果确实保留了两份独立安装，并确认 SideKite 2 可正常使用，再移除 SideKite 1；以后用 SideKite 2 管理自己，以及需要由它管理的 LC。

这里的 1、2 是区分首次安装与自身签名安装，不一定是两个长期保留的应用。**同一应用标识可能直接覆盖，只有一份时不要再执行“删除第一份”。**需要并存两份时，按应用支持的方式区分标识和名称；不假定登录、配对和续签任务会自动迁移。

该流程补充的是“自身未进入续签列表”的处理，当前公开 README 没有说明所有版本都必须先保留两份副本，具体以应用提示和续签列表为准。如果 LC、SideKite 1、SideKite 2 同时存在，会临时占三个侧载应用名额，另需核对 App ID 余量；删除第一份后通常回到两个。

已有官方 LC＋SideStore 时，可以完成 SideKite 自身的签名与续签管理，而继续保留原 LC，不必为这一步改装 LC。

### 2. 设置 Apple ID 与配对

1. 打开 SideKite，进入 **Management／管理 → Apple ID & Renewal／Apple ID 与续签**。
2. 添加或选择自己的 Apple ID，完成登录及双重验证。若准备续签原有 LC，核对原签名账号和团队。
3. 按 SideKite 当前版本的设备连接提示导入或准备本设备配对文件，先核对连接是否可用。

该页面提供 **Automatic Renewal** 和 **Renew & Install** 等入口。当前版本的中文翻译可能不同，参照英文名称定位。

**系统条件分别看：**SideKite 可以运行在 iOS 17+；作者公开的免 VPN 直连 PoC 测试过 **26.4.2、27.0、27.0.1**，并要求有效的 **Classic／Lockdown 配对记录**。它与桌面助手生成的 Remote Pairing 用途不同，应按应用当前提示配置。

公开 PoC 支持 Wi-Fi，或蜂窝网络加开启个人热点；纯蜂窝且不开热点、飞行模式或完全离线不支持该路径。应用对免回环功能的说明更宽泛，实际以设备测试为准。

### 3. 按需由 SideKite 签名安装独立 LC

- [官方独立 LC：Nightly LiveContainer.ipa](https://github.com/LiveContainer/LiveContainer/releases/download/nightly/LiveContainer.ipa)
1. 下载独立 `LiveContainer.ipa`，在 SideKite 导入，选择自己的 Apple ID 签名并安装。
2. 打开 LC，验证至少一个容器应用可运行。
3. 在 SideKite **Apple ID & Renewal** 的待续签应用列表中确认 LC，执行 **Renew & Install／续签并安装**。
4. 确认 LC 本体的安装结果和到期时间延长。如果 LC 没有出现在续签列表，按应用内说明将相应签名安装任务纳入管理，不把“系统里已有 LC”视为已接管续签。

**现有一体包的数据迁移需单独确认。**独立 LC 的安装能力不保证现有一体包的数据、App Group 或设置完整迁移。先确认 SideKite 的签名和设备连接能力，再决定是否切换现有 LC；LC 本体续签与客体应用 JIT 分别检查。

### 4. 测试免 VPN 自动续签

1. 在 Wi-Fi 下关闭全部 VPN，先完成 LC 本体的 **Renew & Install**，确认到期时间延长。
2. 在 SideKite **Apple ID & Renewal → Automatic Renewal／自动续签**中按提示启用并选择管理目标；LC 和 SideKite 自身的续签都应分别确认。
3. 开启系统对 SideKite 的后台 App 刷新和通知，测试期间关闭低电量模式，不强制划掉其后台。
4. 记录最后一次手动续签时间、LC 到期时间。保持 VPN 关闭，观察一晚或约 24 小时。
5. 查看 **Last automatic attempt／最后自动尝试**的时间及详情，并核对 LC 有效期是否延长。时间应早于本次打开应用，才有助于确认后台执行。

官方展示图还有 **Renewal & Automation／续签与自动化**入口，包含快捷指令与控制中心功能。通过用户手动触发或快捷指令续签，与应用自主后台续签分别记录。

### 5. 切回官方 LC 3.8.18＋SideStore

**只安装了 SideKite 时，原官方 LC＋SideStore 仍在，无需回装。**继续打开原 LC 和内置 SideStore 即可。

如果演示结束必须能继续原官方环境，尤其没有数据线，应优先保留原一体包，采用第 1 节的演示方式。下方覆盖回装是有前提的恢复流程，不作为必定成功的保证。

若已经把原 LC 覆盖成独立版或 Ultimate，准备按以下条件回装：

1. 提前保存 **原始官方 3.8.18 一体 IPA**、重要客体应用数据和配对文件。Nightly 链接会更新，不能保证以后下载仍是 3.8.18。
2. 使用当前仍可正常签名安装的 SideKite，或仍可工作的内置 SideStore，导入保存的一体 IPA。设备通道可用时可无线回装，不必因更换安装包而改用 USB。
3. 沿用原签名 Apple ID，核对原应用标识和团队，保留所需扩展。要覆盖同一份 LC，不能把目标改成新的 Bundle ID。
4. 保留现有 LC，通过覆盖安装恢复；安装前后核对数据，不能承诺所有容器和设置都自动无损恢复。
5. 打开恢复后的一体包，重新选择配对文件并设为首选，登录原签名 Apple ID，手动刷新 LC 本体。

无线回装需要当前签名工具、证书和设备通道仍可用。SideKite 的免 VPN 能力不会自动赋予恢复后的 SideStore；恢复后按 SideStore 自己的连接条件续签。如果所有设备端安装入口都失效，需要使用 [电脑无线助手](12-wireless-install.md)等可用入口恢复。

## 六、确认安装与续签成功

- LC 能打开，重要容器应用与数据可用。
- LC 本体手动续签成功，实际到期时间延长。
- 启用自动续签后，出现晚于最后一次手动操作的后台成功记录，并确认有效期继续延长。
- 若目标是免 VPN，确认签名安装或后台续签过程中始终没有 VPN 连接；需要 JIT 时另行检查目标客体应用。

自动续签和免 VPN 是两项独立能力，都满足才达到“日常不用外置 VPN、由工具自动维护 LC 签名”的目标。没有后台记录时，先检查调度和连接条件；一晚没有触发不能证明长期不支持。

## 七、当前选择建议与来源

**保留现有可用环境，先比较续签能力。**希望一个包集中操作，选择 Ultimate；优先尝试摆脱外置 VPN，选择 SideKite＋LC。希望沿用官方维护的一体包，选择官方 LC＋SideStore。三条路线并列表示可选择的使用方案，各有自己的系统和连接条件。

原理简述：签名工具向 Apple 获取有效签名材料，完成重签，再经设备服务安装续签结果。Ultimate 使用内置 SideStore；SideKite 使用自己的签名和管理功能，并声明已实现免 VPN 设备直连。免费账号限制、配对与后台调度仍然存在。

- [LiveContainer 官方项目](https://github.com/LiveContainer/LiveContainer)与 [Nightly](https://github.com/LiveContainer/LiveContainer/releases/tag/nightly)。
- [Ultimate 项目](https://github.com/123huaiyy/LiveContainer-Ultimate)与 [免回环技术整合请求 #18](https://github.com/123huaiyy/LiveContainer-Ultimate/issues/18)。
- [SideKite 项目](https://github.com/zhosix/sidekite)、[2.3.0 免回环功能发布](https://github.com/zhosix/sidekite/releases/tag/v2.3.0)与 [官方网站操作展示](https://sidekite.zhosix.com/)。
- [ldprobe 公开技术验证](https://github.com/zhosix/ldprobe)：普通应用免 VPN 访问本机 lockdownd 的方法；PoC 只验证未认证查询，作者说明完整连接已集成到 SideKite，不能用 PoC 代替签名安装和自动续签实测。
- [SideStore 配对与登录](03-sidestore.md)和 [常见问题](04-troubleshooting.md)。

版本链接按本次核对固定；Nightly 链接会更新。具体支持情况以安装包、系统版本和实际设备结果为准。
