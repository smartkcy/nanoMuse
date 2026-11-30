# Stelby 品牌

Stelby 基于 [nanoMuse](https://github.com/nano-muse/nanoMuse) 二次开发，遵循 GPL-3.0-or-later。独立名称与图标用于区分本仓库和上游。英文短句为 “A little star by your side.”。

![Stelby 图标](../app-icon.png)

## 标志 {#the-mark}

标志由暖黄色的圆润四角星、小圆孔和米白色环绕轨迹组成，使用深蓝底色。矢量母版为 `assets/brand/stelby-mark.svg`，由选定的生成概念图描摹、简化而来。`assets/brand/stelby-icon.svg` 和 `stelby-icon-1024.png` 是应用图标，`stelby-cover.png` 是 README 头图。

应用图标代表软件本身。现有默认小龙与用户选择的形象仍代表对话中的助手。本次修改不替换已保存的名字或形象。

## 颜色 {#colour}

| 设计变量 | 值 | 用途 |
|---|---|---|
| 深蓝 | `#252744` | 图标底色，以及黄色背景上的深色文字 |
| 深色蓝 | `#191B32` | 深色图标外观 |
| 星星 | `#FFD877` | 星星和深色主题强调色 |
| 轨迹 | `#FFF8EA` | 轨迹和浅色细节 |
| 浅色操作 | `#454972` | 浅色主题操作按钮和链接 |
| 浅色选中 | `#EEEDF6` | 选中行和标签 |

保持标志朝向和周围留白。通知栏与 Android 主题图标使用单色轮廓，彩色图标保留星星与轨迹的颜色区分。iOS 安装图标输出不透明方图，由系统裁切圆角。

## 重新生成 {#regeneration}

在仓库根目录使用 Python 3.11 或更高版本，安装 Playwright 与 Chromium 后运行：

```sh
python scripts/rebrand.py
python scripts/gen-brand-assets.py
python scripts/gen-android-icons.py
python scripts/gen-ios-icons.py
python scripts/rebrand.py --check
cd web && npm run check && npm run build
```

生成器同时更新桌面插件内联路径、iOS 登录和启动资源、旧版 Android 图标、通知矢量、桌面各尺寸图标与网页图标文件。既有 `nanomuse-*` 资源文件名保留为兼容入口。修改母版和生成器，不直接修改生成文件。

## 兼容与上游 {#compatibility-and-upstream}

公开应用名称为 Stelby。Kotlin 包名、Gradle namespace、应用与 bundle ID、Python 包和 CLI 命令、URL scheme、协议头和既有存储路径保留原有标识，以继续读取已有数据并维护上游子树。这不会生成可与上游同时安装的独立应用。

中继服务名称仍为 nanoMuse Cloud，配置地址保持原样。尚未配置独立地址的源码、问题反馈、隐私和历史发布链接仍指向上游。README 下载链接安装的是上游发布版本，获取 Stelby 需要构建本仓库源码。

Windows 默认关闭官方自动更新。设置 `NANOMUSE_ENABLE_OFFICIAL_UPDATES=1` 可显式启用既有上游更新渠道，但可能重新安装上游品牌版本。分发独立维护的更新前，应配置自己的发布渠道。

保留 `LICENSE`、`NOTICE`、第三方许可与上游署名。更名不改变许可、版本号、账号数据和上游成果归属。
