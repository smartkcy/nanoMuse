#!/usr/bin/env python3
"""从阿备母图生成 iOS 图标，保留 Xcode 与外观选择器已有资源名称。"""

from __future__ import annotations

import sys

from brand_assets import ROOT, save_icon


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
    jobs = {iconset / "Icon-1024.png", iconset / "Icon-1024-Dark.png"}
    # 同步上游遗留的备用母图，避免资源目录继续携带旧品牌图标。
    for path in sorted(iconset.glob("*.png")):
        if path.name not in {"Icon-1024.png", "Icon-1024-Dark.png"}:
            jobs.add(path)
    for name in ("Light", "Dark", "LegacyLight", "LegacyDark"):
        jobs.add(alternate / f"AppIcon-{name}.png")
    for path in sorted(jobs):
        save_icon(path, 1024)
    print(f"Generated {len(jobs)} iOS icons")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
