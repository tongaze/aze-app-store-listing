import copy
import importlib.util
import io
import json
import re
import shutil
import tempfile
import unittest
import subprocess
import sys
from unittest.mock import patch

from PIL import Image, ImageFont
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/aze-app-store-listing"
SPEC = importlib.util.spec_from_file_location("validation", SKILL / "scripts/validate_release.py")
validation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validation)


class PackageTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "kit"
        shutil.copytree(ROOT / "examples/package", self.root)
        self.path = self.root / "manifest.json"
        self.data = json.loads(self.path.read_text(encoding="utf-8"))
        self.fields = self.data["locales"]["en-US"]

    def check(self, status, contains=None):
        self.path.write_text(json.dumps(self.data))
        output = io.StringIO()
        with redirect_stdout(output):
            actual = validation.main(self.path)
        self.assertEqual(actual, status, output.getvalue())
        if contains:
            self.assertIn(contains, output.getvalue())

    def test_full(self):
        self.check(0)

    def test_copy_single_locale(self):
        self.data["scope"] = "copy"
        del self.fields["creative_assets"]
        for key in ("icons", "platforms", "sizes"):
            del self.data[key]
        self.check(0)

    def test_screenshots_only(self):
        self.data["scope"] = "screenshots"
        del self.data["icons"], self.fields["description"], self.fields["creative_assets"]
        self.check(0)

    def test_wrong_primary_resolution(self):
        self.data["sizes"]["iphone"] = [8, 8]
        Image.new("RGB", (8, 8)).save(self.root / self.fields["screenshots"]["iphone"][0])
        self.check(1, "outside kit primary-display profile")

    def test_corrupt_image(self):
        path = self.root / self.fields["screenshots"]["iphone"][0]
        path.write_bytes(path.read_bytes()[:100])
        self.check(1, "unreadable image")

    def test_outside_path(self):
        self.fields["editable"] = ["../outside"]
        self.check(1, "outside package")

    def test_missing_documents(self):
        (self.root / "copy/en-US.md").unlink()
        (self.root / "evidence.md").unlink()
        self.check(1, "evidence")

    def test_copy_drift(self):
        self.fields["description"] = "Changed only in manifest"
        self.check(1, "missing from copy file")

    def test_utf8_budget(self):
        self.fields["keywords"] = "草" * 34
        self.check(1, "102")

    def test_subtitle_budget(self):
        self.fields["subtitle"] = "x" * 31
        self.check(1, "length 31")

    def test_update(self):
        self.data["release_type"] = "update"
        self.check(1, "whats_new")
        self.fields["whats_new"] = "Tap again to undo."
        with (self.root / "copy/en-US.md").open("a", encoding="utf-8") as handle:
            handle.write("\nTap again to undo.\n")
        self.check(0)

    def test_invalid_shape(self):
        self.data = []
        self.check(1, "JSON object")

    def test_pending(self):
        self.data["pending"] = ["Confirm the support URL."]
        self.check(2, "PENDING")

    def test_legacy_bilingual(self):
        del self.data["schema_version"], self.data["scope"]
        self.data["locales"]["zh-Hans"] = copy.deepcopy(self.fields)
        shutil.copy(self.root / "copy/en-US.md", self.root / "copy/zh-Hans.md")
        self.check(0, "Legacy")

    def test_alpha(self):
        path = self.root / self.fields["screenshots"]["iphone"][0]
        with Image.open(path) as image:
            image.convert("RGBA").save(path)
        self.check(1, "transparency")

    def test_full_optional_poster(self):
        self.data["sizes"]["poster"] = self.data["sizes"]["iphone"]
        self.fields["poster"] = self.fields["screenshots"]["iphone"][0]
        self.check(1, "poster_copy required")
        self.fields["poster_copy"] = dict(headline="Herbs", subheadline="Today's list", highlights=["Tap to mark"])
        self.check(0)

    def test_missing_each_placement_and_preview(self):
        for release in ("first", "update"):
            self.data["release_type"] = release
            if release == "update":
                self.fields["whats_new"] = "Updated herb list."
                with (self.root / "copy/en-US.md").open("a", encoding="utf-8") as handle:
                    handle.write("\nUpdated herb list.\n")
            self.check(0)
            for key, value in self.fields["creative_assets"].items():
                with self.subTest(release=release, missing=key):
                    path = self.root / value
                    backup = path.rename(path.with_suffix(".bak"))
                    try:
                        self.check(1, f"ERROR en-US.creative_assets.{key}: missing")
                    finally:
                        backup.rename(path)

    def test_missing_locale_artwork(self):
        self.data["locales"]["fr"] = copy.deepcopy(self.fields)
        shutil.copy(self.root / "copy/en-US.md", self.root / "copy/fr.md")
        del self.data["locales"]["fr"]["creative_assets"]
        self.check(1, "fr.creative_assets.header")

    def test_bad_header_format(self):
        art = self.fields["creative_assets"]
        art["header"] = "art/header.jpg"
        Image.new("RGB", (3840, 1646)).save(self.root / art["header"])
        self.check(1, "product page header must be a PNG")

    def test_search_profile(self):
        art = self.fields["creative_assets"]
        art["search_results"] = "art/search.jpg"
        for size in [(1917, 1278), (1920, 1281), (3843, 2562), (3840, 2560)]:
            with self.subTest(size=size):
                Image.new("RGB", size).save(self.root / art["search_results"])
                if size == (3840, 2560):
                    self.check(0)
                else:
                    self.check(1, "expected 3:2")

    def test_duplicate_and_damaged_previews(self):
        art = self.fields["creative_assets"]
        dest = self.root / art["header_preview"]
        for key in ("header", "search_results_preview"):
            shutil.copy(self.root / art[key], dest)
            self.check(1, "must differ")
        dest.write_bytes(b"broken")
        self.check(1, "unreadable image")

    def test_rebuild_demo_artwork(self):
        art = self.fields["creative_assets"]
        for file in art.values():
            (self.root / file).unlink()
        subprocess.run([sys.executable, "-IB", "source/artwork.py"], cwd=self.root, check=True)
        cmd = [sys.executable, "-IB", SKILL / "scripts/placement_previews.py",
               art["header"], art["search_results"]]
        subprocess.run(cmd + ["preview"], cwd=self.root, check=True)
        self.check(0)
        bad = subprocess.run(cmd + ["art"], cwd=self.root, capture_output=True)
        self.assertIn(b"preserve originals", bad.stderr)
        self.check(0)

    def test_watch_layout(self):
        spec = importlib.util.spec_from_file_location("compose", SKILL / "scripts/compose.py")
        compose = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(compose)
        layout = json.loads((SKILL / "assets/watch-layout.json").read_text(encoding="utf-8"))
        source, final = self.root / "input.png", self.root / "out.png"
        Image.new("RGB", (416, 496), "#ff0080").save(source)
        original = source.read_bytes()
        # Use Pillow's embedded font so CI needs no system fonts or private captures.
        fonts = {size: ImageFont.load_default(size=size) for size in
                 [round(416 * 3 * layout[k]) for k in ("font_fraction", "subtitle_fraction")]}
        with patch.object(compose.ImageFont, "truetype", side_effect=lambda _, size, **kw: fonts[size]):
            compose.render(source, final, layout, "demo")
            with Image.open(final) as image:
                self.assertEqual((image.size, image.mode), ((416, 496), "RGB"))
                self.assertEqual(image.getpixel((208, 270)), (255, 0, 128))
            with self.assertRaisesRegex(ValueError, "separate"):
                compose.render(source, source, layout, "demo")
            layout["headline"] = "Too wide " * 10
            with self.assertRaisesRegex(ValueError, "margins"):
                compose.render(source, final, layout, "demo")
        self.assertEqual(source.read_bytes(), original)

    def test_skill_entry_and_links(self):
        self.assertIn(f"name: {SKILL.name}\n", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn(f"${SKILL.name} ", (SKILL / "agents/openai.yaml").read_text(encoding="utf-8"))
        for path in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if "://" not in link:
                    self.assertTrue((path.parent / link.split("#")[0]).is_file(), link)
