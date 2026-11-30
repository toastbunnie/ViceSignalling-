# Vice Signalling 简体中文汉化补丁

为 **Vice Signalling** 制作的简体中文本地化补丁。在等待官中的期间制作了该补丁，希望帮助到啃生肉苦手的玩家减轻阅读时翻阅词典的负担～请多多支持制作组Memento H和游戏本体！🥰🥰

## 下载

- [下载最新版汉化补丁（ViceSignalling.zip）](https://github.com/toastbunnie/ViceSignalling-/releases/latest/download/ViceSignalling.zip)
- [查看所有 Releases](https://github.com/toastbunnie/ViceSignalling-/releases)

## 安装

1. 关闭游戏，并下载、解压补丁压缩包。
2. 将解压出的整个补丁文件夹放到游戏安装目录中，确保它与 `Vice Signalling.exe` 位于同一级目录。
3. 双击补丁文件夹中的 `Install.cmd`，等待安装器完成检查和安装。
4. 启动游戏，在 **Settings / 设置** 的语言选项中选择“简体中文”。之后也可以在该菜单切换回其他语言。

安装器会检查游戏版本及目标文件。若游戏版本不匹配，或发现内容不同的同名文件，安装将停止以避免覆盖文件。请勿在游戏运行时安装。

## 卸载

关闭游戏后，双击补丁文件夹中的 `Uninstall.cmd`。卸载工具会根据安装记录移除本补丁安装且未被修改的文件；其他文件及已修改的文件会保留。

## 兼容性与说明

- 面向 **Windows 64 位 Mono 版**游戏；安装器仅接受经过测试的游戏版本。
- 如需尝试 Direct3D 11，可在 Steam 游戏属性的启动选项中添加 `-force-d3d11`，或使用游戏目录中的 `Start Vice Signalling DX11.cmd`。此设置为可选项。
- 若已安装其他 BepInEx、翻译器或汉化补丁，请先确认兼容性。
- 补丁包含 BepInEx、XUnity.AutoTranslator、Unity Doorstop 等组件；相关许可证及说明见 [`licenses`](https://github.com/toastbunnie/ViceSignalling-/tree/main/licenses) 目录。

## 致谢

翻译与补丁制作：**Toastbunnie（兔司）**

更多具体说明请参阅仓库中的 [`使用说明.txt`](https://github.com/toastbunnie/ViceSignalling-/blob/main/%E4%BD%BF%E7%94%A8%E8%AF%B4%E6%98%8E.txt)。
