"""将用户指定的中继地址注入构建工作区，服务器地址不写入版本库。"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
OFFICIAL_URL = "https://cloud.nanomuse.cn"
OFFICIAL_HOST = "cloud.nanomuse.cn"


def checked_origin(value: str) -> str:
    """仅允许不含认证信息、路径及查询参数的 HTTPS 服务地址。"""
    if any(character in value for character in "\r\n\t"):
        raise ValueError("中继地址不能包含控制字符")
    parsed = urlsplit(value.strip())
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("中继地址必须是无用户名密码的 HTTPS 地址")
    if parsed.path not in ("", "/") or parsed.query or parsed.fragment:
        raise ValueError("中继地址不能包含路径、查询参数或片段")
    if parsed.port not in (None, 443):
        raise ValueError("私人安装包仅接受标准 HTTPS 端口")
    if not re.fullmatch(
        r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)*[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?",
        parsed.hostname,
    ):
        raise ValueError("中继主机名必须是标准域名或 IPv4 地址")
    return "https://" + parsed.netloc.lower()


def replace_expected(path: Path, old: str, new: str, count: int) -> None:
    """替换前核对预期匹配数量，源码结构变化时停止而非静默漏配。"""
    source = path.read_text(encoding="utf-8")
    if source.count(old) != count:
        raise ValueError(f"{path.relative_to(ROOT)} 的配置位置与预期不符")
    path.write_text(source.replace(old, new), encoding="utf-8")


def main() -> None:
    """按平台生成私人构建设置和可追溯清单，不处理任何登录凭据。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", choices=("windows", "ios", "android"), required=True)
    parser.add_argument("--relay-url", required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    origin = checked_origin(args.relay_url)
    host = urlsplit(origin).hostname or ""
    replacements: list[tuple[str, str, str, int]]
    if args.platform == "ios":
        replacements = [("android/src/ios/NanoMuse/NanoMuseCloud.swift", OFFICIAL_URL, origin, 1)]
    elif args.platform == "android":
        # 登录中继与媒体凭据白名单必须使用同一个私服，避免媒体请求漏带登录信息。
        replacements = [
            (
                "android/src/android/app/src/main/java/io/github/nanomuse/cloud/NanoMuseCloud.kt",
                OFFICIAL_URL,
                origin,
                1,
            ),
            (
                "android/src/android/app/src/main/java/io/github/nanomuse/media/MediaModels.kt",
                OFFICIAL_HOST,
                host,
                1,
            ),
        ]
    else:
        replacements = [
            ("harness/dsh-nanomuse/cordis.patch.yml", OFFICIAL_URL, origin, 1),
            ("harness/dsh-nanomuse/src/cloud.ts", OFFICIAL_URL, origin, 2),
            ("harness/dsh-nanomuse/src/nudges.ts", OFFICIAL_URL, origin, 1),
            ("harness/desktop/src/proxy.ts", OFFICIAL_HOST, host, 1),
            ("nanomuse/config.py", OFFICIAL_URL, origin, 1),
            ("config/config.example.toml", OFFICIAL_URL, origin, 1),
            ("nanomuse/llm/session.py", OFFICIAL_HOST, host, 1),
            (
                "harness/desktop/src/main.ts",
                'process.platform === "win32" && process.arch === "x64" && app.isPackaged && !screenshotFlag && process.env.NANOMUSE_ENABLE_OFFICIAL_UPDATES === "1"',
                'process.platform === "win32" && process.arch === "x64" && app.isPackaged && !screenshotFlag && process.env.NANOMUSE_ENABLE_OFFICIAL_UPDATES === "1" /* 私人构建默认关闭官方自动更新。 */',
                1,
            ),
        ]
    # 先核对全部位置，避免检查到一半才发现源码不匹配。
    for name, old, _, count in replacements:
        if (ROOT / name).read_text(encoding="utf-8").count(old) != count:
            raise ValueError(f"{name} 的配置位置与预期不符")
    if args.check_only:
        print("PRIVATE_BUILD_CONFIGURATION_CHECKED", args.platform, len(replacements))
        return
    for name, old, new, count in replacements:
        replace_expected(ROOT / name, old, new, count)
    manifest = {
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "platform": args.platform,
        "relay_url": origin,
        "credentials_embedded": False,
        "official_auto_update_disabled": args.platform == "windows",
        "files": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name, *_ in replacements
        },
    }
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("PRIVATE_BUILD_CONFIGURED", args.platform)


if __name__ == "__main__":
    main()
