# Stelby brand

Stelby is a personal AI assistant derived from [nanoMuse](https://github.com/nano-muse/nanoMuse), licensed under GPL-3.0-or-later. Its name and icon distinguish this checkout from upstream. The short English line is “A little star by your side.”

![Stelby icon](app-icon.png)

## The mark

The mark is a soft yellow four-point star with a small eye opening and an ivory orbit, on a navy square. The vector master is `assets/brand/stelby-mark.svg`. It was traced and simplified from the selected generated concept. `assets/brand/stelby-icon.svg` and `stelby-icon-1024.png` are the app tile; `stelby-cover.png` is the README header.

The app icon identifies the application. The existing default dragon and user-selected faces still identify the assistant inside conversations. This change does not replace saved names or faces.

## Colour

| Token | Value | Use |
|---|---|---|
| Navy | `#252744` | Icon tile and dark text on yellow |
| Dark navy | `#191B32` | Dark icon appearance |
| Star | `#FFD877` | Star and dark-theme accent |
| Orbit | `#FFF8EA` | Orbit and light detail |
| Light action | `#454972` | Light-theme actions and links |
| Light selection | `#EEEDF6` | Selected rows and tags |

Keep the mark upright and leave its clear space intact. Small notifications and Android themed icons use a single colour. Full-colour icons keep the star and orbit distinct. iOS install icons are opaque square images; the system applies its own corner mask.

## Regeneration

Run these commands from the repository root with Python 3.11 or later and Playwright with Chromium installed:

```sh
python scripts/rebrand.py
python scripts/gen-brand-assets.py
python scripts/gen-android-icons.py
python scripts/gen-ios-icons.py
python scripts/rebrand.py --check
cd web && npm run check && npm run build
```

The generators also refresh the desktop plugin's inline paths, the iOS sign-in and launch assets, legacy Android icons, notification vectors, desktop icon sizes and web manifests' icon files. Existing `nanomuse-*` asset filenames remain compatibility aliases. Change the master and generators instead of editing generated files.

## Compatibility and upstream

The public app name is Stelby. Kotlin packages, Gradle namespace, application and bundle IDs, Python packages and CLI commands, URL schemes, protocol headers and existing storage paths retain their previous identifiers. This keeps existing data readable and the upstream subtree maintainable; it does not create a separately installable application alongside upstream.

The relay's service name remains nanoMuse Cloud, and its configured address is unchanged. Source, issue, privacy and historical release links continue to point to upstream where no independent destination has been configured. README download links install upstream releases, not a Stelby build. Build this checkout to obtain Stelby.

Windows automatic upstream updates are disabled by default. `NANOMUSE_ENABLE_OFFICIAL_UPDATES=1` explicitly enables the existing upstream update channel; it can install the upstream identity again. Configure a separate release channel before distributing independently maintained updates.

Keep `LICENSE`, `NOTICE`, third-party notices and upstream credits. The name change does not change licensing, version numbers, account data or the ownership of upstream work.
