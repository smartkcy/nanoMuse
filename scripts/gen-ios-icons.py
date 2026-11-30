#!/usr/bin/env python3
"""从 Stelby 母版生成 iOS 图标，保留 Xcode 与外观选择器已有资源名称。"""

from __future__ import annotations

import sys

from brand_assets import ROOT, TILE_DARK, icon_svg, render_jobs


def main(argv: list[str] | None = None) -> int:
    """iOS 自行裁切圆角，所有安装图标输出为不透明的 1024 像素方图。"""
    args = sys.argv[1:] if argv is None else argv
    if args in (["-h"], ["--help"]):
        print(__doc__)
        return 0
    if args:
        raise SystemExit("usage: gen-ios-icons.py")
    ios = ROOT / "android/src/ios"
    iconset = ios / "Assets.xcassets/AppIcon.appiconset"
    alternate = ios / "Resources/AlternateIcons"
    if not iconset.is_dir():
        raise SystemExit(f"{iconset} not found")
    light = icon_svg(rounded=False)
    dark = icon_svg(rounded=False, background=TILE_DARK)
    jobs = [(iconset / "Icon-1024.png", light, 1024), (iconset / "Icon-1024-Dark.png", dark, 1024)]
    # 同步上游遗留的备用母图，避免资源目录继续携带旧品牌图标。
    for path in sorted(iconset.glob("*.png")):
        if path.name not in {"Icon-1024.png", "Icon-1024-Dark.png"}:
            jobs.append((path, dark if "dark" in path.stem.lower() else light, 1024))
    for name in ("Light", "Dark", "LegacyLight", "LegacyDark"):
        jobs.append((alternate / f"AppIcon-{name}.png", dark if "Dark" in name else light, 1024))
    render_jobs(jobs)
    print(f"Generated {len(jobs)} iOS icons")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
