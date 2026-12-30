"""v2 checks exercise the installed-style CLI against local, public fixtures."""
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/aze-app-store-listing"


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "inputs"
        shutil.copytree(ROOT / "examples/package", self.root)
        self.output = self.root.parent / "portable 中文 #"
        self.data = json.loads((self.root / "manifest.json").read_text(encoding="utf-8"))
        self.data.update(schema_version=2, app=dict(bundle_id="org.example.Plot", version="1",
                                                    copyright="Demo", primary_category="Lifestyle"))
        self.locale = self.data["locales"]["en-US"]
        self.row = dict(order=1, raw="raw/garden.png", editable="source/layout.json",
                        final=self.locale["screenshots"]["iphone"][0])
        self.locale.update(copy_file="copy/en-US.md", screenshot_sources={"iphone": [self.row]},
                           support_url="https://example.org/support", privacy_url="https://example.org/privacy")
        with (self.root / self.locale["copy_file"]).open("a", encoding="utf-8") as doc:
            doc.write("\nhttps://example.org/support\nhttps://example.org/privacy\n")

    def run_cli(self, expected, needle, build=False):
        path = self.root / "manifest.json"
        path.write_text(json.dumps(self.data))
        task = ["build_review.py", path, self.output] if build else ["validate_release.py", path]
        result = subprocess.run([sys.executable, "-IB", SKILL / "scripts" / task[0], *task[1:]],
                                capture_output=True, encoding="utf-8")
        log = result.stdout + result.stderr
        self.assertEqual(result.returncode, expected, log)
        self.assertIn(needle, log)
        self.assertNotIn("Traceback", log)

    def test_mac_profiles(self):
        self.data["platforms"] = ["macos"]
        self.data["icons"] = {"macos": self.data["icons"]["ios"]}
        self.locale["screenshots"] = {"macos": [self.row["final"]]}
        self.locale["screenshot_sources"] = {"macos": [self.row]}
        for size in [(1280, 800), (1440, 900), (2560, 1600), (2880, 1800)]:
            self.data["sizes"] = {"macos": list(size)}
            Image.new("RGB", size).save(self.root / self.row["final"])
            self.run_cli(0, "Mac build icon")
        for bad in [(1800, 2880), (1920, 1200), (1920, 1080)]:
            self.data["sizes"]["macos"] = list(bad)
            self.run_cli(1, "outside kit")
        self.data["sizes"]["macos"] = [2880, 1800]
        del self.data["icons"]["macos"]
        self.run_cli(1, "provide icon")

    def test_mac_composition(self):
        from unittest.mock import patch
        from PIL import ImageFont
        import runpy
        render = runpy.run_path(str(SKILL / "scripts/compose.py"))["render"]
        layout = json.loads((SKILL / "assets/macos-layout.json").read_text(encoding="utf-8"))
        layout.update(headline="Real UI", canvas=[1280, 800])
        raw, dest = self.root / "window.png", self.root / "result.png"
        Image.new("RGBA", (500, 300), "#ff8000").save(raw)
        original = raw.read_bytes()
        with patch.object(ImageFont, "truetype", return_value=ImageFont.load_default(size=45)):
            render(raw, dest, layout, "demo")
        self.assertEqual(original, raw.read_bytes())
        with Image.open(dest) as img:
            self.assertEqual((img.size, img.mode), ((1280, 800), "RGB"))
            self.assertEqual(img.getpixel((640, 400)), (255, 128, 0))

    def test_allowlisted_delivery_and_snapshot(self):
        (self.root / "local-only.txt").write_text("never include")
        attack = "</script><script>alert(1)</script>"
        self.locale["aso"] = attack
        self.run_cli(0, "OPEN", build=True)
        html = (self.output / "index.html").read_text(encoding="utf-8")
        self.assertNotIn(attack, html)
        self.assertNotIn(str(self.root), html)
        self.assertNotIn("fetch(", html)
        self.assertFalse((self.output / "local-only.txt").exists())
        with ZipFile(self.output / "downloads/release.zip") as archive:
            self.assertNotIn("local-only.txt", archive.namelist())
            self.assertNotIn("downloads/release.zip", archive.namelist())
            self.assertIn("index.html", archive.namelist())
            for path in ("manifest.json", self.row["raw"], self.row["final"], self.row["editable"],
                         self.locale["copy_file"], "evidence.md"):
                self.assertEqual(archive.read(path), (self.root / path).read_bytes())
        self.run_cli(1, "new delivery directory", build=True)

    def test_partial_and_pending(self):
        self.data["scope"] = "copy"
        for key in ("screenshots", "screenshot_sources", "raw", "editable", "creative_assets", "privacy_url"):
            self.locale.pop(key)
        self.run_cli(2, "privacy_url missing", build=True)
        self.assertTrue((self.output / "index.html").exists())
        self.assertFalse((self.output / "raw").exists())

    def test_mismatched_slot(self):
        for key, value in (("order", 2), ("raw", "other.png"), ("final", "icons/ios.png"),
                           ("editable", "source/missing.json")):
            original = self.row[key]
            self.row[key] = value
            self.run_cli(1, "en-US.iphone", build=True)
            self.row[key] = original
            self.assertFalse(self.output.exists())

    def test_invalid_source_paths(self):
        for value in ("https://example.org/x", "../outside", ".hidden", "a\\b", "source/../evidence.md",
                      "source//layout.json", "./evidence.md", "C:/outside.txt"):
            self.locale["editable"].append(value)
            self.run_cli(1, "outside package", build=True)
            self.locale["editable"].pop()

    def test_symlink(self):
        try:
            (self.root / "link").symlink_to(self.root / "evidence.md")
        except OSError as exc:
            if getattr(exc, "winerror", None) == 1314:
                self.skipTest("Windows account lacks permission to create symlinks")
            raise
        self.locale["editable"].append("link")
        self.run_cli(1, "outside package", build=True)

    def test_duplicate_and_corrupt_sources(self):
        self.locale["screenshots"]["iphone"].append(self.row["final"])
        self.locale["screenshot_sources"]["iphone"].append(dict(self.row, order=2))
        self.run_cli(1, "duplicate screenshot")
        (self.root / self.row["raw"]).write_text("bad")
        self.run_cli(1, "unreadable image")

    def test_notes_and_urls(self):
        self.data["app"]["review_notes"] = "字" * 1334
        self.run_cli(1, "4000 bytes")
        self.data["app"].pop("review_notes")
        self.locale["support_url"] = "file:///tmp"
        self.run_cli(1, "HTTP(S)")


class ReadmeTests(unittest.TestCase):
    def test_docs_and_examples(self):
        commands = []
        for path in ("README.md", "README.zh-Hans.md"):
            doc = (ROOT / path).read_text(encoding="utf-8")
            for url in re.findall(r"\]\(([^)]+)\)", doc):
                if "://" not in url:
                    self.assertTrue((ROOT / url.split("#")[0]).is_file(), url)
            self.assertEqual(len(re.findall(r"^## ", doc, re.M)), 3)
            commands.append(re.findall(r"\x60{3}(sh|powershell)\n(.*?)\x60{3}", doc, re.S))
        self.assertEqual([shell for shell, _ in commands[0]], ["sh", "powershell"])
        self.assertEqual(*commands)
        sample = ROOT / "examples/mac-package"
        for file in ["compose.py", "placement_previews.py"]:
            self.assertEqual((sample / "source" / file).read_bytes(), (SKILL / "scripts" / file).read_bytes())
        self.assertEqual((sample / "source/PocketPlotMac.swift").read_bytes(),
                         (ROOT / "examples/PocketPlotMac.swift").read_bytes())
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "demo-review"
            proc = subprocess.run([sys.executable, "-IB", SKILL / "scripts/build_review.py",
                                   sample / "manifest.json", output], encoding="utf-8", capture_output=True)
            self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
            self.assertIn("PENDING en-US.support_url", proc.stdout)
            self.assertTrue((output / "index.html").is_file())
            for lang in ("zh-Hans", "en-US"):
                with ZipFile(output / f"downloads/{lang}-macos-final.zip") as z:
                    self.assertEqual(z.namelist(), [f"screenshots/{lang}/macos/0{i}.png" for i in (1, 2)])
