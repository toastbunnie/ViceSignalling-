# Vice Signalling 简体中文汉化补丁

为 **Vice Signalling** 制作的简体中文本地化补丁。在等待官中的期间制作了该补丁，希望帮助到啃生肉苦手的玩家减轻阅读时翻阅词典的负担～请多多支持制作组Memento H和游戏本体！🥰🥰

## 下载

- [下载最新版汉化补丁（ViceSignalling.zip）](https://github.com/toastbunnie/ViceSignalling-/releases/latest/download/ViceSignalling.zip)
- [查看所有 Releases](https://github.com/toastbunnie/ViceSignalling-/releases)

## 安装

关闭游戏，把解压出的 `ViceSignalling-zh-CN` 文件夹放进游戏目录，使它和 `Vice Signalling.exe` 同级。Steam 版可通过 **管理 → 浏览本地文件** 找到游戏目录。itch.io 版的游戏目录是解压出的 `Vice_Signalling_1.1.0` 文件夹。

| 平台 | 安装 | 卸载 |
| --- | --- | --- |
| Windows 64 位（Steam / itch.io） | 双击 `Install.cmd` | 双击 `Uninstall.cmd` |
| Steam Deck / Linux（Proton） | 在补丁目录打开终端，运行 `bash ./Install-SteamDeck.sh` | 在补丁目录运行 `bash ./Uninstall-SteamDeck.sh`，再移除 Steam 启动参数 |

Steam Deck 请在桌面模式操作。脚本需要 `python3`，安装后在 Steam 的 **属性 → 兼容性** 启用 Proton，并将下方内容填入 **通用 → 启动选项**。

```sh
WINEDLLOVERRIDES="winhttp=n,b" %command%
```

Steam 版从 Steam 启动，itch.io 版双击 `Vice Signalling.exe`。在 **Settings / 设置** 的语言选项中选择“简体中文”。可在同一菜单切回其他语言。升级时先关闭游戏并卸载旧补丁，再安装新版。安装器校验游戏程序集和同名文件，卸载器按记录移除仍与原来一致的补丁文件。

## 兼容性与说明

- Windows 已验证 Steam 构建 `25281955` 和 itch.io 独立版 `1.1.0`。Steam Deck / Linux 通过 Proton 运行 Steam 的 Windows 构建，待实机运行验证。
- 遇到 Direct3D 12 图形设备错误时，可以在 Steam 启动选项末尾加上 `-force-d3d11`。Windows 也可使用游戏目录内的 `Start Vice Signalling DX11.cmd`。
- 若已安装其他 BepInEx、翻译器或汉化补丁，请先确认兼容性。
- 相关组件和字体许可证随包提供，见 `licenses` 目录。

## 仓库文件说明

- `translations/`：三张译文 CSV，是译文的唯一来源，修改译文只改这里。
- `payload/`：补丁本体（BepInEx、插件、字体），打包时原样收进成品。
- `install.ps1` / `uninstall.ps1`：Windows 安装与卸载脚本，`Install.cmd` / `Uninstall.cmd` 是它们的双击入口。
- `steam_deck.py`：Steam Deck / Linux 的安装与卸载逻辑，`Install-SteamDeck.sh` / `Uninstall-SteamDeck.sh` 是它的命令行入口。
- `build.py` / `Build.cmd`：打包脚本，把译文和本体打成发布用的 ZIP。
- `game-versions.json`：受支持的游戏程序集校验值。
- `licenses/`：第三方组件与字体的许可证。

## 修改译文与打包

在源码仓库的 `translations` 目录维护三张 CSV 的「中文译文」列。请保留列名、编号、原文、变量、富文本标签和原有换行。保存后双击 `Build.cmd`，或在终端运行 `python3 build.py`。构建需要 Python 3.8 或更新版，仅使用标准库。

第二张表的「itch.io 1.1.0 原文」列记录了两处不同的英文拼写。每行的两种原文共用该行的中文译文。

脚本从 CSV 生成对白映射、离线词典和长文本规则，校验后写入 `dist/ViceSignalling.zip`。将这个 ZIP 上传到 GitHub Release 即可沿用现有下载地址。命令行可用 `--output` 指定成品路径，用 `--translations` 指定另一套包含三张 CSV 的译文目录。

## 致谢

翻译与补丁制作：**Toastbunnie（兔司）**
