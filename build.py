"""Build the Windows and Proton patch from the editable translation tables."""

import argparse
import base64
import csv
import re
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
PACKAGE = "ViceSignalling-zh-CN"
TABLES = (
    ("01_剧情原文.csv", "编号", "原文"),
    ("02_本地化表差异及补充.csv", "剧情编号", "本地化表原文"),
    ("03_已发现的界面和补充文本.csv", None, "原文"),
)
RELEASE_FILES = (
    "README.md", "使用说明.txt", "Install.cmd", "Uninstall.cmd",
    "install.ps1", "uninstall.ps1", "Install-SteamDeck.sh", "Uninstall-SteamDeck.sh",
    "steam_deck.py", "game-versions.json",
)
LANGUAGE_DIR = "payload/BepInEx/plugins/ViceChineseLanguage"
TEXT_DIR = "payload/BepInEx/Translation/zh-CN/Text"
AUTOTRANSLATOR_CONFIG = "payload/BepInEx/config/AutoTranslatorConfig.ini"
SPEAKER = re.compile(r"^([^:\n]{1,40}):\s*")
EFFECT = re.compile(r"</?(?:shake|wave)>", re.IGNORECASE)
NOPARSE = "<noparse></noparse>"
ITCH_SOURCE = "itch.io 1.1.0 原文"


def read_rows(directory, filename, id_col, source_col):
    path = directory / filename
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        required = {source_col, "中文译文"}
        if id_col:
            required.add(id_col)
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{filename} 缺少列：{', '.join(sorted(required))}")
        for row in reader:
            if None in row or None in row.values() or not row["中文译文"].strip():
                raise ValueError(f"{filename} 第 {reader.line_num} 行的列数或译文有误")
            yield row


def variants(source, translation):
    pairs = [(source.strip(), translation.strip())]
    source_speaker = SPEAKER.match(pairs[0][0])
    translation_speaker = SPEAKER.match(pairs[0][1])
    if source_speaker and translation_speaker and source_speaker[1] == translation_speaker[1]:
        pairs.append((pairs[0][0][source_speaker.end():], pairs[0][1][translation_speaker.end():]))
    for source, translation in list(pairs):
        without_effects = (EFFECT.sub("", source), EFFECT.sub("", translation))
        if without_effects != (source, translation):
            pairs.append(without_effects)
    for source, translation in pairs:
        if source.strip() and translation.strip() and source != translation:
            yield source, translation
            yield NOPARSE + source, NOPARSE + translation


def encode(value):
    return base64.b64encode(value.encode("utf-8")).decode("ascii")


def escape(value):
    # Keep literal Yarn backslashes as in the existing XUnity dictionary.
    return value.replace("=", r"\=").replace("\r", r"\r").replace("\n", r"\n")


def build_translations(source_dir, max_length):
    dialogue = {}
    rules = {}
    conflicts = set()
    counts = []
    for priority, (filename, id_col, source_col) in enumerate(TABLES):
        rows = list(read_rows(source_dir, filename, id_col, source_col))
        counts.append(len(rows))
        if not rows:
            raise ValueError(f"{filename} 是空表")
        for row in rows:
            translation = row["中文译文"]
            ident = row[id_col] if id_col else ""
            sources = [row[source_col]]
            if row.get(ITCH_SOURCE):
                sources.append(row[ITCH_SOURCE])
            for source in sources:
                if ident and source and translation != source:
                    key = (ident, source)
                    if key in dialogue and dialogue[key] != translation:
                        raise ValueError(f"{filename} 中同一剧情编号和原文存在不同译文：{ident}")
                    dialogue[key] = translation
                for key, value in variants(source, translation):
                    previous = rules.get(key)
                    if previous and previous[1] != value:
                        conflicts.add(key)
                    # Table order defines priority. Within one table keep the first match.
                    if previous is None or priority > previous[0]:
                        rules[key] = (priority, value)
    for prefix in ("", NOPARSE):
        key = prefix + "English (en)"
        if key in rules:
            rules[key] = (rules[key][0], prefix + "英语 (en)")

    dialogue_lines = ["\t".join(map(encode, (*key, value))) for key, value in sorted(dialogue.items())]
    rule_lines = [f"{escape(key)}={escape(value)}" for key, (_, value) in rules.items()]
    long_keys = [encode(key) for key in rules if len(key.encode("utf-16-le")) // 2 > max_length]
    generated = {
        f"{LANGUAGE_DIR}/dialogue.tsv": lines_bytes(dialogue_lines, "ascii"),
        f"{LANGUAGE_DIR}/longkeys.txt": lines_bytes(long_keys, "ascii"),
        f"{TEXT_DIR}/用户译文.txt": lines_bytes(rule_lines, "utf-8-sig", "\r\n"),
    }
    print(f"译文行数 {' / '.join(map(str, counts))}，对白映射 {len(dialogue)}，文本规则 {len(rules)}，长文本规则 {len(long_keys)}")
    if conflicts:
        print(f"同原文不同译文 {len(conflicts)} 项，按表优先级构建")
    return generated


def lines_bytes(lines, encoding, newline="\n"):
    value = newline.join(lines) + newline if lines else ""
    return value.encode(encoding)


def pack(output, source_dir):
    config = (ROOT / AUTOTRANSLATOR_CONFIG).read_text(encoding="utf-8-sig")
    limit = re.search(r"^MaxCharactersPerTranslation=(\d+)$", config, re.MULTILINE)
    if not limit:
        raise ValueError(f"{AUTOTRANSLATOR_CONFIG} 缺少有效的 MaxCharactersPerTranslation")
    max_length = int(limit[1])
    generated = build_translations(source_dir, max_length)
    files = set(RELEASE_FILES) | set(generated)
    for directory in ("licenses", "payload"):
        for path in (ROOT / directory).rglob("*"):
            if path.is_file() and not any(part.startswith(".") for part in path.relative_to(ROOT).parts):
                files.add(path.relative_to(ROOT).as_posix())
    files.add("payload/.doorstop_version")
    required = {
        "payload/winhttp.dll", "payload/doorstop_config.ini", "payload/GenKiMin2TC-R.otf",
        "payload/BepInEx/core/BepInEx.Preloader.dll",
        "payload/BepInEx/patchers/ViceFontPreloader.dll",
        f"{LANGUAGE_DIR}/ViceChineseLanguage.dll",
        "payload/BepInEx/plugins/ViceFontLoader/ViceFontLoader.dll",
        "payload/BepInEx/plugins/XUnity.AutoTranslator/XUnity.AutoTranslator.Plugin.Core.dll",
        "licenses/BepInEx-LICENSE.txt", "licenses/GenKi-OFL-1.1.txt",
    }
    missing = required.difference(files)
    if missing:
        raise ValueError(f"缺少发布文件：{', '.join(sorted(missing))}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / output.name
        with ZipFile(temporary, "w") as archive:
            for filename in sorted(files):
                value = generated[filename] if filename in generated else (ROOT / filename).read_bytes()
                if filename.endswith(".sh"):
                    value = value.replace(b"\r\n", b"\n")
                entry = ZipInfo(f"{PACKAGE}/{filename}")
                entry.create_system = 3
                entry.external_attr = (0o100755 if filename.endswith(".sh") else 0o100644) << 16
                archive.writestr(entry, value, compress_type=ZIP_DEFLATED)
        with ZipFile(temporary) as archive:
            corrupted = archive.testzip()
            if corrupted:
                raise ValueError(f"ZIP 校验失败：{corrupted}")
        temporary.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--translations", type=Path, default=ROOT / "translations", help="包含三张 CSV 的目录")
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "ViceSignalling.zip", help="成品 ZIP 路径")
    args = parser.parse_args()
    try:
        pack(args.output.resolve(), args.translations.resolve())
    except (OSError, ValueError, csv.Error) as error:
        print(f"打包失败：{error}", file=sys.stderr)
        return 1
    print(f"打包完成：{args.output.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
