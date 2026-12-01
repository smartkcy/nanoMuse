"""品牌替换只改变公开身份，已有路径、服务契约和归属信息必须保留。"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("stelby_rebrand", ROOT / "scripts/rebrand-stelby.py")
assert SPEC and SPEC.loader
BRAND = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BRAND)


@pytest.mark.parametrize(
    "text",
    [
        "https://github.com/nano-muse/nanoMuse/releases",
        '"https://github.com/nano-muse/nanoMuse/releases"',
        "nanoMuse/avatar",
        'join(process.env.LOCALAPPDATA, "nanoMuse", "sandbox-temp")',
        'private const val REPO = "nanoMuse"',
        "nanoMuse Cloud is unavailable",
        "// nanoMuse: upstream integration",
        "Copyright 2026 nanoMuse contributors",
        "abei is derived from nanoMuse under GPL-3.0-or-later.",
    ],
)
def test_compatibility_and_attribution_are_not_renamed(text: str) -> None:
    assert BRAND.branded_text(text) == text


def test_display_names_change_without_rewriting_urls_and_repeated_runs_are_stable() -> None:
    text = "Welcome to nanoMuse. Meet nanoMuse: https://github.com/nano-muse/nanoMuse"
    expected = "Welcome to abei. Meet abei: https://github.com/nano-muse/nanoMuse"
    assert BRAND.branded_text(text) == expected
    assert BRAND.branded_text(expected) == expected
    assert (
        BRAND.branded_text('zh ? "Stelby 没能启动" : "Stelby could not start"')
        == 'zh ? "阿备 没能启动" : "abei could not start"'
    )
    assert BRAND.branded_text('"阿备 · abei"') == '"阿备 · abei"'
    assert (
        BRAND.branded_text('"About Stelby": "关于 Stelby"', locale="zh")
        == '"About abei": "关于 阿备"'
    )
    assert BRAND.branded_text("nanoMuseの設定，与nanoMuse对话") == "abeiの設定，与abei对话"


def test_check_mode_keeps_bytes_and_apply_keeps_utf8_and_crlf(tmp_path: Path) -> None:
    path = tmp_path / "labels.ts"
    before = '"你好 nanoMuse"\r\n'.encode()
    path.write_bytes(before)
    assert BRAND.rebrand_file(path, check=True)
    assert path.read_bytes() == before
    assert BRAND.rebrand_file(path, check=False)
    assert path.read_bytes() == '"你好 阿备"\r\n'.encode()
    assert not BRAND.rebrand_file(path, check=False)


def test_ios_install_icons_have_no_alpha_channel() -> None:
    for path in (ROOT / "android/src/ios/Assets.xcassets/AppIcon.appiconset").glob("*.png"):
        png = path.read_bytes()
        assert png[:8] == b"\x89PNG\r\n\x1a\n"
        assert int.from_bytes(png[16:20], "big") == 1024
        assert int.from_bytes(png[20:24], "big") == 1024
        assert png[25] == 2, f"{path.name} must be RGB without an alpha channel"


def test_model_source_keeps_english_keys_and_translates_chinese_values() -> None:
    """同一行的英文 gettext 键和中文译文必须同步且保持可检索。"""
    source = '  "Sign in to nanoMuse Cloud": "登录 nanoMuse Cloud",\n'
    result = BRAND.model_source_text(source, ROOT / "web/src/i18n/zh-CN.ts")
    assert '"Sign in to Official model source"' in result
    assert '"登录 官方模型源"' in result
    assert BRAND.model_source_text(result, ROOT / "web/src/i18n/zh-CN.ts") == result


def test_model_source_translates_android_resources_and_keeps_legacy_lookup() -> None:
    """模型源只改显示值，旧名称兼容识别和提供商 ID 继续保留。"""
    xml = '<string name="nm_cloud_title">nanoMuse Cloud</string>'
    assert "官方模型源" in BRAND.model_source_text(
        xml, ROOT / "android/src/android/app/src/main/res/values-zh/nm_strings.xml"
    )
    legacy = 'let legacySourceNames = ["nanoMuse Cloud"] // legacy\n'
    assert (
        BRAND.model_source_text(legacy, ROOT / "android/src/ios/NanoMuse/NanoMuseCloud.swift")
        == legacy
    )


@pytest.mark.parametrize(
    "relative",
    [
        "web/src/screens/AccountScreen.tsx",
        "web/src/screens/ChatScreen.tsx",
        "web/src/screens/GoalsScreen.tsx",
        "web/src/screens/AvatarStudioScreen.tsx",
        "harness/dsh-nanomuse/src/client/AccountPage.tsx",
        "harness/dsh-nanomuse/src/client/MuseHeader.tsx",
        "harness/dsh-nanomuse/src/client/AllowanceWays.tsx",
        "harness/dsh-nanomuse/src/client/About.tsx",
        "android/src/ios/NanoMuse/NanoMuseAccountView.swift",
        "android/src/ios/NanoMuse/NanoMuseShell.swift",
        "android/src/android/app/src/main/java/io/github/nanomuse/ui/cloud/CloudAccountScreen.kt",
        "android/src/android/app/src/main/java/com/openminis/app/ui/chat/ChatScreen.kt",
    ],
)
def test_user_interfaces_do_not_mount_github_star_prompts(relative: str) -> None:
    """跨端静态验收：登录、任务、目标、额度和关于页面不能重新挂载求 Star 组件。"""
    source = (ROOT / relative).read_text(encoding="utf-8")
    assert "StarNudgeOnce" not in source
    assert "NanoMuseStarCard(" not in source
    assert "StarNudgeCard(" not in source
    assert "openStar(" not in source
