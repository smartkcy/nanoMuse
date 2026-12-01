# abei brand

The Chinese name is 阿备; the English name is lowercase **abei**. This fork derives from [nanoMuse](https://github.com/nano-muse/nanoMuse) and retains GPL-3.0-or-later licensing and upstream attribution.

![abei icon](app-icon.png)

## Master artwork

`assets/brand/abei-icon-source.png` is the user-approved 1254×1254 RGB master: a smiling ivory lowercase a, an orange leaf, and a deep teal background. Full-color platform assets resize this image without redrawing or recoloring it.

Web SVG files embed the same PNG. iOS installation icons are opaque RGB squares at 1024×1024. Android adaptive foregrounds and monochrome notification icons extract the mark from the master. Windows assets include PNGs and a multiple-size ICO. Legacy asset filenames and resource IDs remain compatible while their contents use the current artwork.

## Names and regeneration

Chinese copy and Chinese iOS launcher labels use 阿备. English and other locales use abei. Email uses both names and links to the configured deployment. The account model provider remains “Official model source” and requires sign-in.

Install Pillow, Playwright, and Chromium with Python 3.11+, then run:

```sh
python scripts/rebrand.py
python scripts/gen-brand-assets.py
python scripts/gen-android-icons.py
python scripts/gen-ios-icons.py
python scripts/rebrand-stelby.py --check
```

The old rebrand script filename is retained for existing callers. Asset generation does not compile EXE, APK, or IPA installers.

## Compatibility

Keep application and bundle IDs, namespaces, Python packages, CLI names, protocol headers, URL schemes, account storage, and data paths. Preserve configured models, credentials, LICENSE, NOTICE, source links, third-party licensing, and upstream history. Windows upstream auto-updates remain disabled by default; independently maintained releases need their own update channel.
