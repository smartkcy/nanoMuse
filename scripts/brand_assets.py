"""Stelby 图标的共享读取和渲染，保留现有资源路径以兼容各端构建。"""

from __future__ import annotations

import html
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "assets" / "brand"
TILE = "#252744"
TILE_DARK = "#191B32"
STAR = "#FFD877"
ORBIT = "#FFF8EA"


def mark_layers() -> tuple[float, list[tuple[str, str]]]:
    """读取母版的原始路径与颜色，缩放交给平台渲染器处理。"""
    root = ET.fromstring((BRAND / "stelby-mark.svg").read_text(encoding="utf-8"))
    size = float(root.attrib["viewBox"].split()[2])
    layers = [(p.attrib["d"], p.attrib["fill"]) for p in root.findall("{*}path")]
    if not layers or size <= 0:
        raise ValueError("Stelby mark has no drawable paths")
    return size, layers


def icon_svg(*, rounded: bool = True, background: str = TILE, mono: str | None = None) -> str:
    """生成方形或圆角图标，通知与单色主题使用同一轮廓。"""
    size, layers = mark_layers()
    paths = "".join(
        f'<path d="{html.escape(path, quote=True)}" fill="{mono or fill}" fill-rule="evenodd"/>'
        for path, fill in layers
    )
    radius = ' rx="27"' if rounded else ""
    rect = f'<rect width="100" height="100"{radius} fill="{background}"/>' if background else ""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
        f'{rect}<g transform="scale({100 / size:.10f})">{paths}</g></svg>'
    )


def render_jobs(jobs: list[tuple[Path, str, int | tuple[int, int]]]) -> None:
    """复用单个浏览器渲染所有尺寸，透明圆角不会带入页面底色。"""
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
                "(element, size) => { element.setAttribute('width', size[0]); element.setAttribute('height', size[1]); }",
                [width, height],
            )
            # 安装图标不能携带 alpha 通道；圆角网页和启动页图标保留透明角。
            opaque = '<rect width="100" height="100" fill=' in svg
            page.screenshot(
                path=str(target),
                omit_background=not opaque,
                scale="css",
                clip={"x": 0, "y": 0, "width": width, "height": height},
            )
        browser.close()


def public_assets() -> None:
    """同步网页、桌面、文档和启动页的品牌资源，旧文件名只作为兼容入口。"""
    svg = icon_svg()
    for relative in (
        "assets/brand/stelby-icon.svg",
        "assets/brand/nanomuse-icon.svg",
        "assets/brand/nanomuse-icon-on-blue.svg",
        "web/public/icon.svg",
        "website/public/nanomuse-icon.svg",
        "cloud/nanomuse_cloud/console/icon.svg",
    ):
        (ROOT / relative).write_text(svg + "\n", encoding="utf-8")
    (BRAND / "nanomuse-mark.svg").write_bytes((BRAND / "stelby-mark.svg").read_bytes())
    jobs: list[tuple[Path, str, int | tuple[int, int]]] = [
        (BRAND / "stelby-icon-1024.png", svg, 1024),
        (BRAND / "nanomuse-icon-source-1024.png", svg, 1024),
        (ROOT / "docs/app-icon.png", svg, 512),
        (ROOT / "web/public/icon-192.png", svg, 192),
        (ROOT / "web/public/icon-512.png", svg, 512),
        (ROOT / "harness/desktop/resources/logo.png", svg, 256),
        (ROOT / "harness/desktop/resources/app-icon.png", icon_svg(rounded=False), 1024),
        (BRAND / "nanomuse-mark-rgba-688.png", icon_svg(background=""), 688),
    ]
    cover = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 600">'
        f'<rect width="1600" height="600" fill="{TILE}"/>'
        f'<svg x="110" y="110" width="380" height="380">{svg}</svg>'
        '<text x="580" y="295" font-family="Segoe UI,Arial,sans-serif" font-size="132" '
        'font-weight="600" fill="#FFF8EA">Stelby</text>'
        '<text x="586" y="375" font-family="Segoe UI,Arial,sans-serif" font-size="38" '
        'fill="#FFD877">A little star by your side.</text></svg>'
    )
    jobs.append((BRAND / "stelby-cover.png", cover, (1600, 600)))
    (BRAND / "stelby-cover.svg").write_text(cover + "\n", encoding="utf-8")
    for size in (16, 24, 32, 48, 64, 128, 256, 512):
        jobs.append((ROOT / f"harness/desktop/resources/icons/{size}x{size}.png", svg, size))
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
        jobs.append((asset / "mark.png", svg, 360))
    render_jobs(jobs)
    # 桌面插件内联相同母版，不依赖运行时网络请求或外部资源路径。
    size, layers = mark_layers()
    generated = (
        "// Generated by scripts/gen-brand-assets.py from assets/brand/stelby-mark.svg.\n"
        f"export const BRAND_SIZE = {size:g}\n"
        f"export const BRAND_PATHS = {json.dumps(layers)} as const\n"
    )
    (ROOT / "harness/dsh-nanomuse/src/client/brand-asset.ts").write_text(
        generated, encoding="utf-8"
    )
