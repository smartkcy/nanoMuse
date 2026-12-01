# 阿备品牌

中文名为「阿备」，英文名为小写「abei」。阿备基于 [nanoMuse](https://github.com/nano-muse/nanoMuse) 二次开发，保留 GPL-3.0-or-later 许可和上游署名。

![阿备图标](../app-icon.png)

## 图标母图

唯一全彩母图为 `assets/brand/abei-icon-source.png`，1254×1254 RGB。它是用户确认的图案：深青背景、米白色小写 a 与笑脸、橙色叶片。正式图标仅按平台尺寸缩放，不重新描绘或改变颜色。

网页 SVG 内嵌同一母图。iOS 图标为 1024×1024 不透明 RGB 方图，圆角交给系统处理。Android 自适应前景、通知栏和主题图标根据母图提取透明或单色轮廓。Windows 提供同图案的 PNG 与多尺寸 ICO。

旧的 `nanomuse-*`、`stelby-*` 文件名和原生资源 ID 作为兼容入口保留，内容全部更新为阿备图标。应用标识与用户的个人助手头像分别保存。

## 文字与模型源

中文界面、权限文案及 iOS 中文桌面名称使用「阿备」，英文与其他语言使用「abei」。邮件发件人显示为「阿备 · abei」，中文正文使用阿备，英文正文使用 abei。页脚链接读取自部署地址。

账户提供的模型统一显示为「官方模型源」；英文为 “Official model source”。用户必须登录才能选择它。

## 生成

使用 Python 3.11+，安装 Pillow、Playwright 和 Chromium 后运行：

```sh
python scripts/rebrand.py
python scripts/gen-brand-assets.py
python scripts/gen-android-icons.py
python scripts/gen-ios-icons.py
python scripts/rebrand-stelby.py --check
```

`rebrand-stelby.py` 为兼容旧调用而保留脚本名，实际应用当前阿备品牌。生成资源不等于编译 EXE、APK 或 IPA；原生安装包需要另行明确构建。

## 兼容性

保留应用包名、bundle ID、Gradle namespace、Python 包、CLI、协议头、URL scheme、账号与数据目录，保证读取既有数据。配置中的模型和密钥沿用现有值。保留 LICENSE、NOTICE、第三方许可、源码链接和上游历史记录。

Windows 默认关闭上游自动更新，以免安装回上游品牌版本。独立维护的更新应使用自己的发布渠道。
