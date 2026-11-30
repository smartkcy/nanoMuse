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
        "nanoMuse/avatar",
        'join(process.env.LOCALAPPDATA, "nanoMuse", "sandbox-temp")',
        'private const val REPO = "nanoMuse"',
        "nanoMuse Cloud is unavailable",
        "// nanoMuse: upstream integration",
        "Copyright 2026 nanoMuse contributors",
        "Stelby is derived from nanoMuse under GPL-3.0-or-later.",
    ],
)
def test_compatibility_and_attribution_are_not_renamed(text: str) -> None:
    assert BRAND.branded_text(text) == text


def test_display_names_change_without_rewriting_urls_and_repeated_runs_are_stable() -> None:
    text = "Welcome to nanoMuse. Meet nanoMuse: https://github.com/nano-muse/nanoMuse"
    expected = "Welcome to Stelby. Meet Stelby: https://github.com/nano-muse/nanoMuse"
    assert BRAND.branded_text(text) == expected
    assert BRAND.branded_text(expected) == expected
    assert BRAND.branded_text("nanoMuseの設定，与nanoMuse对话") == "Stelbyの設定，与Stelby对话"


def test_check_mode_keeps_bytes_and_apply_keeps_utf8_and_crlf(tmp_path: Path) -> None:
    path = tmp_path / "labels.ts"
    before = '"你好 nanoMuse"\r\n'.encode()
    path.write_bytes(before)
    assert BRAND.rebrand_file(path, check=True)
    assert path.read_bytes() == before
    assert BRAND.rebrand_file(path, check=False)
    assert path.read_bytes() == '"你好 Stelby"\r\n'.encode()
    assert not BRAND.rebrand_file(path, check=False)


def test_ios_install_icons_have_no_alpha_channel() -> None:
    for path in (ROOT / "android/src/ios/Assets.xcassets/AppIcon.appiconset").glob("*.png"):
        png = path.read_bytes()
        assert png[:8] == b"\x89PNG\r\n\x1a\n"
        assert int.from_bytes(png[16:20], "big") == 1024
        assert int.from_bytes(png[20:24], "big") == 1024
        assert png[25] == 2, f"{path.name} must be RGB without an alpha channel"
