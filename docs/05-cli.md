# 命令行与可复用工具

普通用户优先使用 [桌面软件](02-desktop.md)，签名工具已内置。下面用于理解软件执行了哪些步骤；源码运行所需的签名二进制从 GitHub Actions 中单独的 `isidecli-平台` artifact 取得，Python 依赖需自行安装。

```bash
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r requirements.txt
chmod +x downloads/isidecli-linux-x86_64
```

示例中的 `YOUR_IP`、`YOUR_BUNDLE_ID`、`YOUR_TEAM_ID`、`YOUR_UDID` 必须替换为自己的值，配对文件放在忽略上传的 `private/`。

## 无线检查

```bash
.venv/bin/python scripts/wireless.py inspect \
  --pairing-file private/RemotePairing.plist --device-ip YOUR_IP --port 49152
```

结果列出 LC 的完整 Bundle ID、版本和可读取的 Team。可用 `--bundle-id` 指定原应用。未找到应用时停止，不要猜一个后缀直接安装。

## 电脑签名

```bash
.venv/bin/python scripts/sign.py \
  --ipa private/LiveContainer+SideStore.ipa \
  --output private/LiveContainer.app \
  --udid YOUR_UDID --team-id YOUR_TEAM_ID \
  --anisette-server ani.iloader.app
```

程序交互读取自己的账号密码，密码不出现在命令行历史里；2FA 根据提示输入。已经在自己电脑 iLoader 钥匙串保存过该账号密码的用户，可显式加 `--use-saved-iloader-account`，只读取输入账号对应的本机凭据。

输出必须是一个尚不存在的 `.app` 目录。签名器默认保留本次成功使用的客户端描述；可用 `ANISETTE_CLIENT_INFO`、`ANISETTE_USER_AGENT` 环境变量覆盖。多团队账号通过 `EXPECTED_TEAM_ID` 选择原团队；证书到上限时停止，不自动撤销证书。

无线命令默认 `--port 0`，自动查找所填设备 IP 对应的服务；指定实际端口后只使用该端口。

## 只做本地身份检查

```bash
.venv/bin/python scripts/wireless.py install \
  --pairing-file private/RemotePairing.plist --device-ip YOUR_IP \
  --app private/LiveContainer.app \
  --bundle-id YOUR_BUNDLE_ID --team-id YOUR_TEAM_ID --check-only
```

`--check-only` 不连接设备。它核对签名应用的 Bundle ID、描述文件 Team、设备 UDID、application-identifier 与有效期；CMS 解码校验不替代 Apple 对完整应用代码签名的最终校验。

## 备份并覆盖安装

```bash
.venv/bin/python scripts/wireless.py install \
  --pairing-file private/RemotePairing.plist --device-ip YOUR_IP \
  --app private/LiveContainer.app \
  --bundle-id YOUR_BUNDLE_ID --team-id YOUR_TEAM_ID \
  --backup-dir private/config-backup-001 \
  --receipt private/installation-receipt.json
```

自动备份小型配置后执行 `Upgrade`，最后重新查询已安装版本和配置。每次选择新的备份目录，避免覆盖旧备份。只要进入安装阶段，失败后就应先查询设备版本再重试。

```bash
.venv/bin/python scripts/wireless.py verify \
  --pairing-file private/RemotePairing.plist --device-ip YOUR_IP \
  --bundle-id YOUR_BUNDLE_ID --backup-dir private/config-backup-001
```

也可以单独使用 `backup-config` 命令做配置备份。`netmuxd` 曾用于前期通道排查，最终成功的安装路径使用用户态 Remote Pairing RSD；正常使用桌面助手无需同时启动 netmuxd。

## 首次无线安装

设备已有本机有效 Remote Pairing，但没有目标应用时，使用 `install --mode first-install`，其余参数与安装命令相同。该模式执行 Install，不要求配置备份目录；若发现相同 Bundle ID 的应用已安装，则停止。默认仍是 upgrade 模式，不能用首次模式替代已有应用的覆盖更新。
