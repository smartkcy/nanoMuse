"""从确认的阿备 PNG 母图导出各端资源，旧文件名仅保留为兼容入口。"""

from __future__ import annotations

import base64
import json
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "assets" / "brand"
TILE = "#00343E"
TILE_DARK = TILE


@lru_cache(maxsize=1)
def source_image() -> Image.Image:
    """只读取用户确认的母图，不重新绘制或改变颜色。"""
    with Image.open(BRAND / "abei-icon-source.png") as image:
        return image.convert("RGB")


def mark_image(size: int) -> Image.Image:
    """提取亮色图案，供系统要求的透明前景及通知栏使用。"""
    image = source_image().resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
    # 背景与主体亮度分离；正式全彩图标始终直接缩放母图。
    image.putalpha(image.convert("L").point(lambda value: max(0, min(255, (value - 65) * 4))))
    return image


def png_uri(size: int = 512, *, mark: bool = False) -> str:
    """内嵌 PNG 供 SVG 和桌面组件使用，不产生运行时网络依赖。"""
    image = (
        mark_image(size) if mark else source_image().resize((size, size), Image.Resampling.LANCZOS)
    )
    output = BytesIO()
    image.save(output, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(output.getvalue()).decode("ascii")


def icon_svg(*, rounded: bool = True, background: str = TILE, mono: str | None = None) -> str:
    """网页使用圆角裁剪，安装图标保留完整方图。"""
    if mono:
        size, layers = mark_layers()
        paths = "".join(f'<path d="{path}" fill="{mono}"/>' for path, _ in layers)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size:g} {size:g}">{paths}</svg>'
        )
    clip = (
        '<defs><clipPath id="tile"><rect width="100" height="100" rx="23"/></clipPath></defs>'
        if rounded and background
        else ""
    )
    attr = ' clip-path="url(#tile)"' if clip else ""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
        f'{clip}<image width="100" height="100"{attr} href="{png_uri(mark=not background)}"/></svg>'
    )


def mark_layers() -> tuple[float, list[tuple[str, str]]]:
    """按行合并单色蒙版，兼容 Android 不支持位图的 VectorDrawable。"""
    size = 256
    mask = mark_image(size).getchannel("A").point(lambda value: 255 if value >= 128 else 0)
    pixels = mask.load()
    runs = []
    for y in range(size):
        x = 0
        while x < size:
            if not pixels[x, y]:
                x += 1
                continue
            start = x
            while x < size and pixels[x, y]:
                x += 1
            runs.append(f"M{start},{y}h{x - start}v1h{start - x}z")
    return float(size), [("".join(runs), "#FFFFFF")]


def save_icon(target: Path, size: int, *, foreground: bool = False) -> None:
    """常规资源直接缩放母图，系统前景资源保留透明通道。"""
    target.parent.mkdir(parents=True, exist_ok=True)
    image = (
        mark_image(size)
        if foreground
        else source_image().resize((size, size), Image.Resampling.LANCZOS)
    )
    image.save(target, optimize=True)


def render_jobs(jobs: list[tuple[Path, str, int | tuple[int, int]]]) -> None:
    """复用浏览器渲染封面和预览图，避免为每张图片重复启动浏览器。"""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(device_scale_factor=1)
        for target, svg, size in jobs:
            width, height = size if isinstance(size, tuple) else (size, size)
            target.parent.mkdir(parents=True, exist_ok=True)
            page.set_viewport_size({"width": width, "height": height})
            page.set_content(f'<body style="margin:0;background:transparent">{svg}</body>')
            page.locator("body > svg").evaluate(
                "(el, size) => {el.setAttribute('width', size[0]); el.setAttribute('height', size[1]);}",
                [width, height],
            )
            page.screenshot(
                path=str(target),
                omit_background=True,
                clip={"x": 0, "y": 0, "width": width, "height": height},
            )
        browser.close()


def public_assets() -> None:
    """同步各端品牌资源，旧文件名的内容也全部换新。"""
    svg = icon_svg()
    for relative in (
        "assets/brand/abei-icon.svg",
        "assets/brand/stelby-icon.svg",
        "assets/brand/nanomuse-icon.svg",
        "assets/brand/nanomuse-icon-on-blue.svg",
        "web/public/icon.svg",
        "website/public/nanomuse-icon.svg",
        "cloud/nanomuse_cloud/console/icon.svg",
    ):
        (ROOT / relative).write_text(svg + "\n", encoding="utf-8")
    mark = icon_svg(background="")
    for relative in (
        "assets/brand/stelby-mark.svg",
        "assets/brand/nanomuse-mark.svg",
        "web/public/mark.svg",
        "cloud/nanomuse_cloud/console/mark.svg",
    ):
        (ROOT / relative).write_text(mark + "\n", encoding="utf-8")
    for relative, size in (
        ("assets/brand/abei-icon-1024.png", 1024),
        ("assets/brand/stelby-icon-1024.png", 1024),
        ("assets/brand/nanomuse-icon-source-1024.png", 1024),
        ("docs/app-icon.png", 512),
        ("web/public/icon-192.png", 192),
        ("web/public/icon-512.png", 512),
        ("harness/desktop/resources/logo.png", 256),
        ("harness/desktop/resources/app-icon.png", 1024),
    ):
        save_icon(ROOT / relative, size)
    save_icon(BRAND / "nanomuse-mark-rgba-688.png", 688, foreground=True)
    cover = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 600">'
        f'<rect width="1600" height="600" fill="{TILE}"/>'
        f'<svg x="110" y="110" width="380" height="380">{svg}</svg>'
        '<text x="580" y="295" font-family="Segoe UI,Arial,sans-serif" font-size="132" font-weight="600" fill="#FFF5E7">abei</text>'
        '<text x="586" y="375" font-family="Microsoft YaHei,Arial,sans-serif" font-size="38" fill="#FFA976">阿备 · 随时在你身边</text></svg>'
    )
    jobs = []
    for name in ("abei-cover", "stelby-cover"):
        (BRAND / (name + ".svg")).write_text(cover + "\n", encoding="utf-8")
        jobs.append((BRAND / (name + ".png"), cover, (1600, 600)))
    render_jobs(jobs)
    for size in (16, 24, 32, 48, 64, 128, 256, 512):
        save_icon(ROOT / f"harness/desktop/resources/icons/{size}x{size}.png", size)
    source_image().save(
        ROOT / "harness/desktop/resources/icon.ico",
        sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)],
    )
    for name in ("NanoMuseLaunchMark", "StelbyBrandMark"):
        asset = ROOT / f"android/src/ios/Assets.xcassets/{name}.imageset"
        asset.mkdir(parents=True, exist_ok=True)
        (asset / "Contents.json").write_text(
            json.dumps(
                {
                    "images": [{"filename": "mark.png", "idiom": "universal"}],
                    "info": {"author": "xcode", "version": 1},
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        save_icon(asset / "mark.png", 360)
    generated = (
        "// Generated by scripts/gen-brand-assets.py from assets/brand/abei-icon-source.png.\n"
    )
    generated += f"export const BRAND_IMAGE = {json.dumps(png_uri(256))}\n"
    (ROOT / "harness/dsh-nanomuse/src/client/brand-asset.ts").write_text(
        generated, encoding="utf-8"
    )
