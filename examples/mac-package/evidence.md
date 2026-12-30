# Pocket Plot · offline Mac demo

Only the AppKit demo and original Pocket Plot artwork are used. App identifiers, version,
category and icon are sample data. No public URLs, storefront record or signed build.
Review localizations and system overlays manually. This fixture is unsuitable for submission.

The built Garden view renders its own 1720 × 940 content with cacheDisplay. Both languages
show the real initial Mint-only state (A, slot 1) and the state after performClick on Basil
(A, slot 2). The first contrasts marked and unmarked rows. The second shows the 2/3 count.
Relaunch resets the set. No history or reminders. Retake both views after UI changes.

Rebuild in a separate copy. Compile source/PocketPlotMac.swift with swiftc, run the binary
with --capture raw, then use python source/compose.py RAW FINAL LAYOUT
"/System/Library/Fonts/STHeiti Medium.ttc" per screenshot_sources row (kit 0.3).
Both finals are 2880 × 1800 RGB PNG. Run python source/artwork.py and
python source/placement_previews.py art/header.png art/search-results.png preview to
reproduce the shared original 3840 × 1646 header, 1920 × 1280 search artwork and safe
crop simulations. Compare the central sprigs at thumbnail size and review live overlays
separately. The 1024 px icon is the sample project's geometric app icon.

## zh-Hans

给阳台养香草、浇水时容易被打断的人。首图用薄荷和罗勒的不同状态回答“刚才浇过没”，第二张展示点击后计数从 1 到 2。关键词围绕盆栽和浇水场景，未测搜索量。

Keywords: 55 bytes.

## en-US

Target kitchen gardeners checking a watering round. Lead with the mixed list, then isolate the basil click. Plant names extend the subtitle’s task vocabulary. Search demand is unmeasured.

Keywords: 42 bytes.
