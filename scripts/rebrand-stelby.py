#!/usr/bin/env python3
"""同步阿备（abei）的公开名称，保留旧脚本名及 nanoMuse 兼容标识。"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUFFIXES = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".kt",
    ".swift",
    ".xml",
    ".plist",
    ".strings",
    ".xcstrings",
    ".pbxproj",
    ".html",
    ".md",
    ".json",
    ".webmanifest",
    ".yml",
    ".mjs",
    ".mts",
    ".sh",
    ".ps1",
    ".toml",
    ".storyboard",
}
PREFIXES = (
    "web/",
    "cloud/console/src/",
    "cloud/console/index.html",
    "cloud/nanomuse_cloud/console/",
    "harness/",
    "nanomuse/",
    "android/src/",
    "docs/",
    "website/",
    "tests/",
    "scripts/desktop-app/",
    "scripts/private-clients/",
    "config/",
    ".github/workflows/",
)
EXCLUDED = (
    "docs/releases/",
    "docs/archive/",
    "docs/briefs/",
    "docs/tasks/",
    "docs/traces/",
    "nanomuse/server/static/",
    "android/src/shared/",
    "cloud/nanomuse_cloud/console/admin/",
)
PROTECTED = re.compile(
    r"```bibtex[\s\S]*?```|nanoMuse: An Open-Source Personal Agent for Every Device You Own|"
    r"(?:\b(?:join|resolve|File)\(|\b(?:home|agents\.home\(\))\s*/)[^\r\n]*|"
    r"https?://[^\s<>\"']+|(?<=/)nanoMuse\b|nanoMuse/[^\s<>\"']+|"
    r"nanoMuse Cloud|nanoMuse Contributors|nanoMuse contributors|"
    r"nanoMuse modifications|Copyright[^\r\n]*|"
    r"(?:from|基于) nanoMuse\b|(?<=LOCALAPPDATA, \")nanoMuse|"
    r"(?<=\[)nanoMuse(?=\]\(https://github\.com/nano-muse/nanoMuse\))|"
    r"(?<=[\"'])nanoMuse:(?=[\"'])|"
    r"(?<=// )nanoMuse:|(?<=<!-- )nanoMuse:|(?<=# )nanoMuse:|nanoMuse-(?:Desktop-)?(?:\d|\$|<)|"
    r"(?:OWNER|REPO)\s*=\s*[\"']nanoMuse[\"']"
)
PUBLIC_NAME = re.compile(r"(?<![A-Za-z0-9_./-])(?:nanoMuse|Stelby|abei|阿备)(?![A-Za-z0-9_/-])")
LEGACY_PUBLIC_NAME = re.compile(r"(?<![A-Za-z0-9_./-])(?:nanoMuse|Stelby)(?![A-Za-z0-9_/-])")
MODEL_SOURCE_NAMES = {
    "en": "Official model source",
    "zh": "官方模型源",
    "zh-CN": "官方模型源",
    "zh-Hans": "官方模型源",
    "zh-Hant": "官方模型來源",
    "zh-rTW": "官方模型來源",
    "de": "Offizielle Modellquelle",
    "es": "Fuente oficial de modelos",
    "fr": "Source officielle de modèles",
    "in": "Sumber model resmi",
    "id": "Sumber model resmi",
    "ja": "公式モデルソース",
    "ko": "공식 모델 소스",
    "ms": "Sumber model rasmi",
    "pl": "Oficjalne źródło modeli",
    "pt-rBR": "Fonte oficial de modelos",
    "pt-BR": "Fonte oficial de modelos",
    "ro": "Sursă oficială de modele",
    "ru": "Официальный источник моделей",
    "th": "แหล่งโมเดลทางการ",
    "tr": "Resmî model kaynağı",
    "fil": "Opisyal na pinagmulan ng modelo",
}
MODEL_SOURCE = re.compile(r"nanoMuse Cloud", re.I)
STRING_LITERAL = re.compile(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|`(?:[^`\\]|\\.)*`')


def model_source_text(text: str, path: Path) -> str:
    """同步各端显示文案和本地化键，保护标为 legacy 的旧名称兼容判断。"""
    relative = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()
    if not relative.startswith(
        (
            "web/",
            "harness/",
            "android/src/",
            "cloud/console/src/",
            "cloud/nanomuse_cloud/console/",
            "nanomuse/",
            "tests/",
        )
    ):
        return text
    locale = "zh-CN" if "zh-CN" in relative else "en"
    resource = re.search(r"/values(?:-([^/]+))?/nm_strings\.xml$", "/" + relative)
    if resource:
        return MODEL_SOURCE.sub(
            MODEL_SOURCE_NAMES.get(resource[1] or "en", MODEL_SOURCE_NAMES["en"]), text
        )
    # 工具说明也可能使用多行字符串，不能只检查普通引号中的单行文案。
    text = re.sub(
        r'"""[\s\S]*?"""',
        lambda match: (
            MODEL_SOURCE.sub("Official model source", match[0])
            if "legacy" not in match[0].lower()
            else match[0]
        ),
        text,
    )
    lines = []
    for line in text.splitlines(keepends=True):
        locale_object = re.match(r"\s*(?:export\s+)?const\s+(en|zh)\b[^=]*=\s*\{", line)
        if locale_object:
            locale = locale_object[1]
        if re.search(r"langTag:\s*['\"]zh['\"]", line):
            locale = "zh"
        elif re.search(r"langTag:\s*['\"]en['\"]", line):
            locale = "en"
        language = re.match(r'^\s*"([a-z]{2,3}(?:-[A-Za-z]+)?)"\s*:\s*\{', line)
        if path.suffix == ".xcstrings" and language and language[1] in MODEL_SOURCE_NAMES:
            locale = language[1]
        if re.search(
            r"legacySourceNames|(?://|#)\s*legacy\b", line, re.I
        ) or line.lstrip().startswith(("//", "#", "*", "/*")):
            lines.append(line)
            continue

        def replace(
            match: re.Match[str], current_line: str = line, current_locale: str = locale
        ) -> str:
            literal = match[0]
            if not MODEL_SOURCE.search(literal):
                return literal
            # gettext 的英文键和译文可能在同一行，键始终使用英文，不能整行替换成中文。
            prefix = current_line[: match.start()].rstrip()
            key = re.match(r"\s*:", current_line[match.end() :]) is not None and (
                not prefix or prefix.endswith(("{", ","))
            )
            language_key = "en" if key else current_locale
            if not key and re.search(
                r'(?:name_zh|label_zh)["\']?\s*:\s*$', current_line[: match.start()]
            ):
                language_key = "zh"
            if not key and re.search(r"[\u3400-\u9fff]", literal):
                language_key = "zh" if current_locale != "zh-Hant" else current_locale
            return MODEL_SOURCE.sub(
                MODEL_SOURCE_NAMES.get(language_key, MODEL_SOURCE_NAMES["en"]), literal
            )

        lines.append(STRING_LITERAL.sub(replace, line))
    return "".join(lines)


def source_localizations(text: str) -> str:
    """为动态模型源名称补齐 iOS 现有语言，保留其他词条的原始排版。"""
    values = json.loads(text)
    if "Official model source" in values["strings"]:
        return text
    languages = sorted(
        {key for entry in values["strings"].values() for key in entry.get("localizations", {})}
    )
    entry = {
        "extractionState": "manual",
        "localizations": {
            language: {"stringUnit": {"state": "translated", "value": MODEL_SOURCE_NAMES[language]}}
            for language in languages
        },
    }
    rendered = json.dumps(entry, ensure_ascii=False, indent=2, separators=(",", " : ")).replace(
        "\n", "\n    "
    )
    newline = "\r\n" if "\r\n" in text else "\n"
    addition = '    "Official model source" : ' + rendered + ",\n"
    return text.replace(
        '  "strings" : {' + newline,
        '  "strings" : {' + newline + addition.replace("\n", newline),
        1,
    )


def branded_text(text: str, *, locale: str = "auto", normalize_current: bool = True) -> str:
    """只替换显示名称，保护服务名称、公开链接、磁盘路径和上游标记。"""
    text = text.replace("nanoMuse Computer Use", "abei Computer Use")
    text = text.replace("Stelby-Desktop", "abei-Desktop").replace(
        "Stelby Computer Use", "abei Computer Use"
    )
    text = text.replace("${APP_NAME:-Stelby}", "${APP_NAME:-abei}")
    text = text.replace("阿备 · 阿备", "阿备 · abei")
    pattern = PUBLIC_NAME if normalize_current else LEGACY_PUBLIC_NAME
    protected: list[str] = []

    def protect(match: re.Match[str]) -> str:
        protected.append(match.group())
        return f"\x00{len(protected) - 1}\x00"

    text = PROTECTED.sub(protect, text)
    if "阿备 · abei" in text:
        protected.append("阿备 · abei")
        text = text.replace("阿备 · abei", f"\x00{len(protected) - 1}\x00")

    def replace_literal(match: re.Match[str]) -> str:
        """gettext 键保持英文，中文译文和中文资源使用中文品牌。"""
        literal = match[0]
        prefix = text[: match.start()].rstrip()
        key = re.match(r"\s*:", text[match.end() :]) is not None and (
            not prefix or prefix.endswith(("{", ","))
        )
        prose = PUBLIC_NAME.sub("", literal)
        chinese = not key and (
            locale.startswith("zh")
            or (
                locale == "auto"
                and (re.search(r"[\u3400-\u9fff]", prose) or literal[1:-1] == "阿备")
            )
        )
        if key:
            literal = literal.replace("阿备", "abei")
        return pattern.sub("阿备" if chinese else "abei", literal)

    parts = []
    end = 0
    for match in STRING_LITERAL.finditer(text):
        parts.append(
            pattern.sub("阿备" if locale.startswith("zh") else "abei", text[end : match.start()])
        )
        parts.append(replace_literal(match))
        end = match.end()
    parts.append(pattern.sub("阿备" if locale.startswith("zh") else "abei", text[end:]))
    text = "".join(parts)
    return re.sub(r"\x00(\d+)\x00", lambda match: protected[int(match[1])], text)


def localized_branding(text: str, path: Path) -> str:
    """按资源语言逐行替换品牌，保留英文检索键和旧名称兼容分支。"""
    relative = path.as_posix()
    default = (
        "zh" if re.search(r"(?:/zh(?:[/-]|\.lproj)|/values-zh|/docs/zh/)", relative) else "auto"
    )
    if re.search(r"/(?:values(?:-[^/]+)?/|[^/]+\.lproj/)", relative) and default != "zh":
        default = "en"
    locale = default
    lines = []
    for line in text.splitlines(keepends=True):
        if re.search(r"legacySourceNames|(?://|#)\s*legacy\b", line, re.I) or (
            path.suffix not in {".md", ".html"} and line.lstrip().startswith(("//", "#", "*", "/*"))
        ):
            lines.append(line)
            continue
        if re.match(r'^    "[^\"]+"\s*:\s*\{', line) and path.suffix == ".xcstrings":
            locale = "en"
        lang = re.match(r'^\s*"(zh-Hans|zh-Hant|en|de|es|fr|ja|ko|ru)"\s*:\s*\{', line)
        if path.suffix == ".xcstrings" and lang:
            locale = lang[1]
        lang = re.search(r"const\s+(zh|en)\b[^=]*=\s*\{|langTag:\s*['\"](zh|en)['\"]", line)
        if lang:
            locale = lang[1] or lang[2]
        if re.search(r"const\s+T\s*=\s*zh\s*\?\s*\{", line):
            locale = "zh"
        elif re.match(r"\s*}\s*:\s*{", line) and locale == "zh":
            locale = "en"
        elif re.match(r"\s*};\s*$", line):
            locale = default
        lines.append(branded_text(line, locale=locale, normalize_current=path.suffix != ".md"))
    return "".join(lines)


def rebrand_file(path: Path, *, check: bool) -> bool:
    """保持原有换行和 UTF-8 编码，检查模式不写入文件。"""
    raw = path.read_bytes()
    if (
        not any(name in raw for name in (b"nanoMuse", b"Stelby", b"abei", "阿备".encode()))
        and path.name != "Localizable.xcstrings"
    ):
        return False
    text = raw.decode("utf-8")
    text_with_sources = model_source_text(text, path)
    if path.name == "Localizable.xcstrings":
        text_with_sources = source_localizations(text_with_sources)
    # 历史新闻记录上游实际发布内容，不随当前产品名称改写。
    if path == ROOT / "README.md" or path.parent == ROOT / "docs/readme":
        parts = re.split(
            r"(^## [^\r\n]*[\s\S]*?)(?=^## |\Z)", text_with_sources, maxsplit=1, flags=re.M
        )
        updated = "".join(
            part if i % 2 else localized_branding(part, path) for i, part in enumerate(parts)
        )
    else:
        updated = localized_branding(text_with_sources, path)
    if updated == text:
        return False
    if not check:
        path.write_bytes(updated.encode("utf-8"))
    return True


def launcher_localizations(*, check: bool) -> list[str]:
    """补齐 iOS 桌面名称本地化，Android 由已有语言资源决定桌面名称。"""
    changed = []
    for path in (ROOT / "android/src/ios").glob("*.lproj/InfoPlist.strings"):
        name = "阿备" if path.parent.name.startswith("zh") else "abei"
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        entry = f'"CFBundleDisplayName" = "{name}";'
        updated = re.sub(r'^"CFBundleDisplayName"\s*=.*?;', entry, text, flags=re.M)
        if updated == text and not re.search(r'^"CFBundleDisplayName"\s*=', text, flags=re.M):
            newline = "\r\n" if "\r\n" in text else "\n"
            updated = text.rstrip() + newline + newline + entry + newline
        if updated != text:
            changed.append(path.relative_to(ROOT).as_posix())
            if not check:
                path.write_bytes(updated.encode("utf-8"))
    return changed


def main() -> int:
    """按受控文件范围同步各端文案，避免递归扫描依赖和构建目录。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8")
    changed = launcher_localizations(check=args.check)
    for relative in tracked.split("\0"):
        if not relative or relative.startswith(EXCLUDED):
            continue
        if not (relative.startswith(PREFIXES) or relative in {"README.md", "pyproject.toml"}):
            continue
        path = ROOT / relative
        if path.suffix not in SUFFIXES or path.name in {
            "AGENTS.md",
            "CLAUDE.md",
            "package-lock.json",
        }:
            continue
        if (
            relative in {"scripts/rebrand-stelby.py", "tests/test_stelby_brand.py"}
            or not path.is_file()
        ):
            continue
        if rebrand_file(path, check=args.check):
            changed.append(relative)
    for relative in changed:
        print(f"  {'stale' if args.check else 'branded'} {relative}")
    print(f"{len(changed)} {'stale' if args.check else 'changed'} files")
    return 1 if args.check and changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
