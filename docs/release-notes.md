LC Wireless 将电脑签名、Remote Pairing 无线连接、小型配置备份、覆盖安装和结果核验合并到一个桌面窗口，可直接输入 Apple 双重验证码。

按自己的系统下载 Linux x86_64、Windows x86_64、macOS Apple Silicon 或 Intel 完整软件包，使用对应 SHA256SUMS 文件校验。Linux 运行 `LCWireless/LCWireless`，Windows 双击 `LCWireless.exe`，macOS 打开 `LCWireless.app`。

二进制与桌面软件均由 GitHub Actions 在对应系统上编译打包。签名工具基于 isideload，保留完整源码、MIT 许可证与上游修改补丁。软件用于已有 LC 的覆盖更新，首次安装和 Remote Pairing 准备见仓库教程。macOS 包未经 Developer ID 公证。

自动备份只包含小型配置文件，请先导出重要客体数据。新图形发布版已执行离线检查和启动测试，尚未重复执行真实设备覆盖安装。
