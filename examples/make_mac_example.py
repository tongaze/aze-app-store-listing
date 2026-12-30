"""Create the public bilingual AppKit fixture in a NEW directory on macOS."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

EXAMPLES = Path(__file__).resolve().parent
SKILL = EXAMPLES.parent / "skills/aze-app-store-listing"
FONT = "/System/Library/Fonts/STHeiti Medium.ttc"
LOCALES = {
    "zh-Hans": {
        "name": "口袋花圃",
        "subtitle": "记下刚浇过的香草",
        "promotional_text": "端起水壶又忘了薄荷浇过没？先看一眼清单。",
        "description": "每浇完一盆，点一下「标记已浇水」。罗勒、薄荷、迷迭香，哪盆还没浇，一眼就知道。\n\n点错了？再点一下就能撤销。清单只记录本次操作，重新启动后恢复示例状态。",
        "keywords": "阳台种植,浇水记录,迷迭香,小盆栽,种香草",
    },
    "en-US": {
        "name": "Pocket Plot",
        "subtitle": "Track which herbs you watered",
        "promotional_text": "About to water the mint twice? Glance at the list before you pour.",
        "description": "Click Mark watered as you move from basil to mint to rosemary. See how many pots you’ve watered in this session.\n\nClick a checkmark to undo a mistake. The sample list resets when you restart the app.",
        "keywords": "garden,basil,mint,rosemary,watering,plants",
    },
}
HEADLINES = {"zh-Hans": ["哪盆浇过了？", "浇完一盆，点一下"],
             "en-US": ["Which herbs did you water?", "One click marks the basil"]}
ASO = {
    "zh-Hans": "给阳台养香草、浇水时容易被打断的人。首图用薄荷和罗勒的不同状态回答“刚才浇过没”，第二张展示点击后计数从 1 到 2。关键词围绕盆栽和浇水场景，未测搜索量。",
    "en-US": "Target kitchen gardeners checking a watering round. Lead with the mixed list, then isolate the basil click. Plant names extend the subtitle’s task vocabulary. Search demand is unmeasured.",
}


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def create(out):
    out.mkdir(parents=True)
    for name in ("source", "raw", "icons", "copy"):
        (out / name).mkdir()
    base = EXAMPLES / "package"
    for name in ("art", "preview"):
        shutil.copytree(base / name, out / name, ignore=shutil.ignore_patterns(".*"))
    shutil.copyfile(base / "icons/ios.png", out / "icons/macos.png")
    for path in (EXAMPLES / "PocketPlotMac.swift", base / "source/artwork.py",
                 SKILL / "scripts/compose.py", SKILL / "scripts/placement_previews.py"):
        shutil.copyfile(path, out / "source" / path.name)
    with tempfile.TemporaryDirectory() as directory:
        app = Path(directory) / "PocketPlot"
        subprocess.run(["swiftc", out / "source/PocketPlotMac.swift", "-o", app], check=True)
        subprocess.run([app, "--capture", out / "raw"], check=True)
    manifest = dict(schema_version=2, scope="full", release_type="first", platforms=["macos"],
                    sizes={"macos": [2880, 1800]}, icons={"macos": {"file": "icons/macos.png", "size": [1024, 1024]}},
                    app=dict(version="1.0", build="1", bundle_id="org.example.PocketPlot",
                             primary_category="Lifestyle", primary_language="zh-Hans",
                             copyright="2026 Pocket Plot Demo"),
                    pending=["离线示例没有线上支持页或隐私政策，不能用于提交。"], locales={})
    art = json.loads((base / "manifest.json").read_text(encoding="utf-8"))["locales"]["en-US"]["creative_assets"]
    for lang, copy in LOCALES.items():
        doc = f"copy/{lang}.md"
        (out / doc).write_text("\n\n".join(f"## {k}\n\n{v}" for k, v in copy.items()) + "\n", encoding="utf-8")
        rows, files, raws = [], [], []
        editable = ["source/artwork.py", "source/PocketPlotMac.swift", "source/compose.py", "source/placement_previews.py"]
        for i, headline in enumerate(HEADLINES[lang], 1):
            raw = f"raw/{lang}-{i:02}.png"
            final = f"screenshots/{lang}/macos/{i:02}.png"
            layout = f"source/{lang}-{i:02}.json"
            design = json.loads((SKILL / "assets/macos-layout.json").read_text(encoding="utf-8"))
            design.update(headline=headline, background=["#d6f2ed", "#ffedbd"][i - 1])
            save(out / layout, design)
            subprocess.run([sys.executable, "-IB", out / "source/compose.py", out / raw, out / final,
                            out / layout, FONT], check=True)
            rows.append(dict(order=i, raw=raw, final=final, editable=layout))
            files.append(final)
            raws.append(raw)
            editable.append(layout)
        manifest["locales"][lang] = dict(copy, copy_file=doc, aso=ASO[lang], creative_assets=art,
                                          raw=raws, editable=editable, screenshots={"macos": files},
                                          screenshot_sources={"macos": rows})
    save(out / "manifest.json", manifest)
    evidence = """# Pocket Plot · offline Mac demo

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
"""
    for lang, brief in ASO.items():
        evidence += f"\n## {lang}\n\n{brief}\n\nKeywords: {len(LOCALES[lang]['keywords'].encode())} bytes.\n"
    (out / "evidence.md").write_text(evidence, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    create(parser.parse_args().output)
