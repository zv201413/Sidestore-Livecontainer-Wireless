# 下载入口

Windows、Linux、macOS Apple Silicon 和 Intel 电脑客户端见 [GitHub Releases](https://github.com/zv201413/Sidestore-Livecontainer-Wireless/releases/tag/v0.2.0-preview.1)，可直接下载，无需登录。所有二进制由同一版本源码在 GitHub 编译，不提交到源码仓库。打开步骤见 [电脑助手教程](../docs/02-desktop.md)。

各平台只提供完整桌面包和 `SHA256SUMS-平台.txt`，共 8 个下载附件。签名工具已包含在完整客户端中，不需要另外下载。发布前自动检查四个平台文件齐全且校验值匹配。

源码运行时可将 Actions 中单独的 `isidecli-平台` artifact 内的签名工具放到本目录；请不要提交下载的二进制。
