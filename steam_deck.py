"""Install the Windows patch into a Steam Play / Proton game directory."""

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
EXE = "Vice Signalling.exe"
ASSEMBLY = "Vice Signalling_Data/Managed/Assembly-CSharp.dll"
LAUNCH_OPTIONS = 'WINEDLLOVERRIDES="winhttp=n,b" %command%'
SHARED = re.compile(
    r"^(BepInEx/core/|BepInEx/plugins/XUnity|BepInEx/config/AutoTranslatorConfig\.ini$"
    r"|winhttp\.dll$|doorstop_config\.ini$|\.doorstop_version$)",
    re.IGNORECASE,
)


def digest(path):
    with path.open("rb") as stream:
        checksum = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
        return checksum.hexdigest()


def game_path(game, relative):
    relative = PurePosixPath(relative.replace("\\", "/"))
    if relative.is_absolute() or not relative.parts or ".." in relative.parts or ":" in relative.parts[0]:
        raise ValueError(f"安装记录中的路径无效：{relative}")
    target = game.joinpath(*relative.parts)
    if target.resolve() != target:
        raise ValueError(f"请检查游戏目录中的链接：{relative}")
    return target


def check_game(game):
    if not (game / EXE).is_file():
        raise ValueError(f"请将补丁文件夹放入 {EXE} 所在目录，或在命令末尾传入游戏目录")
    for cmdline in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            commands = cmdline.read_bytes().split(b"\0")
        except OSError:
            continue
        if any(arg.replace(b"\\", b"/").rsplit(b"/", 1)[-1].lower() == b"vice signalling.exe"
               for arg in commands[:2]):
            raise ValueError("请先关闭游戏")


def save_manifest(manifest, items):
    temporary = manifest.with_suffix(".tmp")
    temporary.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(manifest)


def install(game, manifest):
    assembly = game / ASSEMBLY
    versions = json.loads((ROOT / "game-versions.json").read_text(encoding="utf-8"))
    supported = {checksum.lower() for checksum in versions.values()}
    if not assembly.is_file() or digest(assembly) not in supported:
        raise ValueError("游戏程序集版本与补丁不匹配。请检查 Steam 游戏文件及补丁版本")
    if manifest.exists():
        raise ValueError("检测到安装记录，请先运行卸载")
    payload = ROOT / "payload"
    if not (payload / "winhttp.dll").is_file():
        raise ValueError("补丁文件不完整，请完整解压发布包")

    pending = []
    for source in sorted(payload.rglob("*")):
        relative = source.relative_to(payload).as_posix()
        if not source.is_file() or relative == "Start Vice Signalling DX11.cmd":
            continue
        target = game_path(game, relative)
        checksum = digest(source)
        if target.exists():
            if not target.is_file() or digest(target) != checksum:
                raise ValueError(f"检测到不同的已有文件：{relative}")
        else:
            for parent in target.parents:
                if parent == game:
                    break
                if parent.exists() and not parent.is_dir():
                    raise ValueError(f"目标目录被占用：{parent.relative_to(game)}")
            pending.append((source, target, {"Path": relative, "Hash": checksum}))

    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x", encoding="utf-8") as stream:
        stream.write("[]\n")
    installed = []
    try:
        for source, target, record in pending:
            target.parent.mkdir(parents=True, exist_ok=True)
            installed.append(record)
            try:
                save_manifest(manifest, installed)
                with source.open("rb") as original, target.open("xb") as copy:
                    try:
                        shutil.copyfileobj(original, copy)
                    except OSError:
                        target.unlink()
                        raise
            except OSError:
                installed.pop()
                raise
    except OSError:
        save_manifest(manifest, installed)
        raise
    print(f"安装完成。请在 Steam 启动选项中设置 {LAUNCH_OPTIONS}")


def uninstall(game, manifest):
    if not manifest.is_file():
        raise ValueError("未找到此补丁的安装记录")
    records = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if not isinstance(records, list):
        raise ValueError("安装记录格式有误")
    items = []
    for record in records:
        checksum = record["Hash"]
        if not isinstance(checksum, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", checksum):
            raise ValueError("安装记录中的文件哈希无效")
        items.append((record, game_path(game, record["Path"]), checksum.lower()))
    tracked = {target for _, target, _ in items}
    has_other_plugins = any(
        plugin not in tracked
        for directory in ("plugins", "patchers")
        for plugin in (game / "BepInEx" / directory).rglob("*.dll")
    )
    remaining = []
    for record, target, checksum in items:
        if not target.exists():
            continue
        relative = target.relative_to(game).as_posix()
        shared = has_other_plugins and SHARED.match(relative)
        if shared or not target.is_file() or digest(target) != checksum:
            print(f"保留共享或已修改文件：{relative}")
            remaining.append(record)
        else:
            target.unlink()
    if remaining:
        save_manifest(manifest, remaining)
        print("卸载已处理。共享或已修改文件及安装记录已保留")
    else:
        manifest.unlink()
        if not any(manifest.parent.iterdir()):
            manifest.parent.rmdir()
        print("补丁文件已卸载")
    print(f"请从 Steam 启动选项中移除补丁参数 {LAUNCH_OPTIONS}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "uninstall"))
    parser.add_argument("game_dir", type=Path, nargs="?", default=ROOT.parent)
    options = parser.parse_args()
    try:
        game = options.game_dir.resolve(strict=True)
        check_game(game)
        manifest = game_path(game, "ViceChinesePatch/installed.json")
        if options.action == "install":
            install(game, manifest)
        else:
            uninstall(game, manifest)
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"操作未完成：{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
