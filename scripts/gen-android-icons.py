#!/usr/bin/env python3
"""从阿备母图生成 Android 自适应、单色、通知栏和旧版启动器图标。"""

from __future__ import annotations

import html
import sys
from pathlib import Path

from brand_assets import ROOT, TILE, TILE_DARK, mark_layers, save_icon

RES = ROOT / "android/src/android/app/src/main/res"


def vector(*, mono: bool = False, notification: bool = False, in_app: bool = False) -> str:
    """系统单色主题和通知栏复用母图轮廓，前景尺寸保持在安全区内。"""
    size, layers = mark_layers()
    viewport = 24 if notification else 108
    scale = (20 if notification else 108 if in_app else 72) / size
    offset = 2 if notification else 0 if in_app else 18
    paths = "\n".join(
        f'    <path android:pathData="{html.escape(path, quote=True)}" '
        f'android:fillColor="{"#FFFFFFFF" if mono else fill}" android:fillType="evenOdd" />'
        for path, fill in layers
    )
    return f'''<?xml version="1.0" encoding="utf-8"?>
<!-- nanoMuse: 阿备图标由 scripts/gen-android-icons.py 生成，请修改品牌母版。 -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="{viewport}dp" android:height="{viewport}dp"
    android:viewportWidth="{viewport}" android:viewportHeight="{viewport}">
  <group android:translateX="{offset}" android:translateY="{offset}"
      android:scaleX="{scale:.10f}" android:scaleY="{scale:.10f}">
{paths}
  </group>
</vector>
'''


def write(path: Path, text: str) -> None:
    """按 UTF-8 写入生成资源，重复运行保持内容一致。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    """统一生成各启动器外观及密度，通知栏仍使用系统要求的单色轮廓。"""
    args = sys.argv[1:] if argv is None else argv
    if args in (["-h"], ["--help"]):
        print(__doc__)
        return 0
    if args:
        raise SystemExit("usage: gen-android-icons.py")
    for name in ("ic_launcher_foreground_nm", "ic_launcher_foreground_nm_dark", "ic_stelby_brand"):
        # Compose painterResource 需要直接的 PNG，不能使用 bitmap XML 包装。
        (RES / f"drawable/{name}.xml").unlink(missing_ok=True)
        save_icon(RES / f"drawable-nodpi/{name}.png", 432, foreground=name != "ic_stelby_brand")
    for name, mono, notification in (
        ("ic_launcher_monochrome", True, False),
        ("ic_stat_nanomuse", True, True),
    ):
        write(
            RES / f"drawable/{name}.xml",
            vector(mono=mono, notification=notification, in_app=not notification),
        )
    for name, background in (
        ("ic_launcher", "ic_launcher_background"),
        ("ic_launcher_light", "ic_launcher_bg_force_light"),
        ("ic_launcher_dark", "ic_launcher_bg_force_dark"),
        ("ic_launcher_classic_light", "ic_launcher_bg_force_light"),
        ("ic_launcher_classic_dark", "ic_launcher_bg_force_dark"),
    ):
        write(
            RES / f"mipmap-anydpi-v26/{name}.xml",
            f"""<?xml version="1.0" encoding="utf-8"?>
<!-- nanoMuse: 阿备自适应图标，由 scripts/gen-android-icons.py 生成。 -->
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/{background}" />
    <foreground android:drawable="@drawable/ic_launcher_foreground_nm" />
    <monochrome android:drawable="@drawable/ic_launcher_monochrome" />
</adaptive-icon>
""",
        )
    for folder in ("values", "values-night"):
        write(
            RES / folder / "ic_launcher_background.xml",
            f"""<?xml version="1.0" encoding="utf-8"?>
<!-- nanoMuse: 阿备启动器背景，由 scripts/gen-android-icons.py 生成。 -->
<resources><color name="ic_launcher_background">{TILE}</color></resources>
""",
        )
    write(
        RES / "values/ic_launcher_alt_colors.xml",
        f"""<?xml version="1.0" encoding="utf-8"?>
<!-- nanoMuse: 阿备启动器外观，由 scripts/gen-android-icons.py 生成。 -->
<resources>
    <color name="ic_launcher_bg_force_light">{TILE}</color>
    <color name="ic_launcher_bg_force_dark">{TILE_DARK}</color>
</resources>
""",
    )
    jobs = []
    for density, factor in {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}.items():
        for prefix in ("mipmap", "mipmap-night"):
            folder = RES / f"{prefix}-{density}"
            if not folder.is_dir():
                continue
            for path in folder.glob("ic_launcher*.png"):
                foreground = "foreground" in path.stem
                save_icon(path, round((108 if foreground else 48) * factor), foreground=foreground)
                jobs.append(path)
    print(f"Generated Android vectors and {len(jobs)} raster icons")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
