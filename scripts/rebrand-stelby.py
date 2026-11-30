#!/usr/bin/env python3
"""Apply Stelby's public identity without changing nanoMuse's compatibility identifiers."""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUFFIXES = {
    ".py",
    ".ts",
    ".tsx",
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
PUBLIC_NAME = re.compile(r"(?<![A-Za-z0-9_./-])nanoMuse(?![A-Za-z0-9_/-])")


def branded_text(text: str) -> str:
    """只替换显示名称，保护服务名称、公开链接、磁盘路径和上游标记。"""
    text = text.replace("nanoMuse Computer Use", "Stelby Computer Use")
    protected: list[str] = []

    def protect(match: re.Match[str]) -> str:
        protected.append(match.group())
        return f"\x00{len(protected) - 1}\x00"

    text = PROTECTED.sub(protect, text)
    text = PUBLIC_NAME.sub("Stelby", text)
    return re.sub(r"\x00(\d+)\x00", lambda match: protected[int(match[1])], text)


def rebrand_file(path: Path, *, check: bool) -> bool:
    """保持原有换行和 UTF-8 编码，检查模式不写入文件。"""
    raw = path.read_bytes()
    if b"nanoMuse" not in raw:
        return False
    text = raw.decode("utf-8")
    # 历史新闻记录上游实际发布内容，不随当前产品名称改写。
    if path == ROOT / "README.md" or path.parent == ROOT / "docs/readme":
        parts = re.split(r"(^## [^\r\n]*[\s\S]*?)(?=^## |\Z)", text, maxsplit=1, flags=re.M)
        updated = "".join(part if i % 2 else branded_text(part) for i, part in enumerate(parts))
    elif path.suffix in {".py", ".ts", ".tsx", ".kt", ".swift", ".mjs", ".mts", ".sh"}:
        updated = "".join(
            line if line.lstrip().startswith(("//", "#", "*", "/*")) else branded_text(line)
            for line in text.splitlines(keepends=True)
        )
    else:
        updated = branded_text(text)
    if updated == text:
        return False
    if not check:
        path.write_bytes(updated.encode("utf-8"))
    return True


def main() -> int:
    """按受控文件范围同步各端文案，避免递归扫描依赖和构建目录。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8")
    changed = []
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
