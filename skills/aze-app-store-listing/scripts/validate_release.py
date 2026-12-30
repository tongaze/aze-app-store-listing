"""Validate a release package against the kit's dated primary-display profile."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from urllib.parse import urlsplit
from pathlib import Path, PurePosixPath

# Apple screenshot specifications, reviewed 2026-12-29. One primary set per device.
PROFILE = {
    "iphone": {(1179, 2556), (1206, 2622)},
    "ipad": {(2064, 2752), (2048, 2732)},
    "macos": {(1280, 800), (1440, 900), (2560, 1600), (2880, 1800)},
    "watch": {(422, 514), (410, 502), (416, 496), (396, 484), (368, 448), (312, 390)},
}


LIMITS = {"name": (2, 30), "subtitle": (1, 30), "promotional_text": (0, 170),
          "description": (1, 4000), "keywords": (1, 100), "whats_new": (1, 4000)}
URL_FIELDS = ("privacy_url", "support_url", "marketing_url")


class Review:
    def __init__(self, root):
        self.root = root.resolve()
        self.files = set()
        self.errors = []
        self.manual = []
        self.pending = []

    def error(self, label, message):
        self.errors.append(f"{label}: {message}")

    def file(self, label, value):
        if not isinstance(value, str) or not value:
            self.error(label, "expected a relative file path")
            return None
        try:
            # Manifest and ZIP names always use slash separators, even on Windows.
            name = PurePosixPath(value)
            if (name.is_absolute() or name.as_posix() != value or ".." in name.parts or
                    re.search(r"[\\:\x00-\x1f]", value) or
                    any(part.startswith(".") for part in name.parts)):
                raise ValueError
            path = (self.root / value).resolve()
            path.relative_to(self.root)
            if path == self.root / value and path.is_file() and path.stat().st_size:
                self.files.add(value)
                return path
        except (OSError, ValueError, RuntimeError):
            pass
        self.error(label, f"missing, empty, or outside package: {value}")
        return None

    def image(self, label, name, expected, *, placement=None, alpha=False):
        path = self.file(label, name)
        if not path:
            return
        try:
            from PIL import Image
        except ImportError:
            raise ValueError("Image checks require Pillow. Install requirements.txt in a virtual environment.")
        try:
            with Image.open(path) as image:
                if (image.format, path.suffix.lower()) not in {
                    ("PNG", ".png"), ("JPEG", ".jpg"), ("JPEG", ".jpeg")
                }:
                    self.error(label, "expected PNG or JPEG with matching extension")
                    return
                if placement == "header" and image.format != "PNG":
                    self.error(label, "product page header must be a PNG")
                if placement == "search_results":
                    width, height = image.size
                    if not (1920 <= width <= 3840 and 2 * width == 3 * height):
                        self.error(label, "expected 3:2 from 1920 × 1280 to 3840 × 2560")
                elif expected is not None and list(image.size) != expected:
                    self.error(label, f"got {image.size}, expected {expected}")
                if not alpha and image.has_transparency_data:
                    self.error(label, "remove transparency and alpha channels")
                if getattr(image, "n_frames", 1) != 1:
                    self.error(label, "expected a still image")
                image.verify()
            with Image.open(path) as image:
                image.load()
            return path
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
            self.error(label, f"unreadable image ({exc})")

    def artwork(self, locale, fields):
        art = fields.get("creative_assets", {})
        if not isinstance(art, dict):
            self.error(locale, "creative_assets must be an object")
            art = {}
        seen = {}
        for key in ("header", "search_results", "header_preview", "search_results_preview"):
            label = f"{locale}.creative_assets.{key}"
            size = [3840, 1646] if key == "header" else None
            path = self.image(label, art.get(key), size, placement=key)
            if path:
                # A renamed original or the other placement's preview is not a separate review.
                digest = hashlib.sha256(path.read_bytes()).digest()
                if digest in seen:
                    self.error(label, f"must differ from {seen[digest]}")
                seen[digest] = key

    def copy(self, locale, fields, update):
        path = self.file(locale, f"copy/{locale}.md")
        content = path.read_text(encoding="utf-8") if path else ""
        for key, (minimum, maximum) in LIMITS.items():
            if key == "whats_new" and not update:
                if fields.get(key):
                    self.error(locale, "whats_new applies only to updates")
                continue
            value = fields.get(key, "")
            label = f"{locale}.{key}"
            if not isinstance(value, str):
                self.error(label, "expected text")
                continue
            count = len(value.encode("utf-8")) if key == "keywords" else len(value)
            if not minimum <= count <= maximum or (minimum and not value.strip()):
                self.error(label, f"length {count}, expected {minimum}–{maximum}")
            if path and value and value not in content:
                self.error(label, "manifest value missing from copy file")

        for key in URL_FIELDS:
            value = fields.get(key)
            if value is None or value == "":
                if self.version == 2 and key != "marketing_url":
                    self.pending.append(f"{locale}.{key} missing")
                continue
            url = urlsplit(value) if isinstance(value, str) else None
            if (not url or url.scheme not in ("http", "https") or not url.hostname or
                    url.username is not None or re.search(r"\s", value)):
                self.error(f"{locale}.{key}", "expected public HTTP(S) URL without credentials")
            elif path and value not in content:
                self.error(f"{locale}.{key}", "manifest value missing from copy file")

    def mapping(self, label, fields, platform, files):
        groups = fields.get("screenshot_sources")
        rows = groups.get(platform) if isinstance(groups, dict) else None
        if not isinstance(rows, list) or len(rows) != len(files):
            self.error(label, "provide one screenshot_sources entry per final")
            return
        for order, (name, row) in enumerate(zip(files, rows), 1):
            if (not isinstance(row, dict) or type(row.get("order")) is not int or
                    row["order"] != order or row.get("final") != name):
                self.error(label, f"expected order {order} and matching final")
                continue
            for key in ("raw", "editable"):
                paths = fields.get(key)
                if not isinstance(paths, list) or row.get(key) not in paths:
                    self.error(label, f"slot {order} must reference a listed {key} file")
            if name in (row.get("raw"), row.get("editable")) or row.get("raw") == row.get("editable"):
                self.error(label, "keep raw, editable and final files separate")

    def run(self, manifest):
        if not isinstance(manifest, dict):
            raise ValueError("manifest must be a JSON object")
        version = manifest.get("schema_version", 0)
        if type(version) is not int or version not in (0, 1, 2):
            raise ValueError("unsupported schema_version")
        self.version = version
        if version == 0:
            self.manual.append("Legacy manifest interpreted as a full package.")
        if version == 2 and "scope" not in manifest:
            raise ValueError("declare an explicit scope")
        scope = manifest.get("scope", "full")
        if scope not in ("copy", "screenshots", "full"):
            raise ValueError("scope must be copy, screenshots, or full")
        release = manifest.get("release_type")
        if release not in ("first", "update"):
            raise ValueError("release_type must be first or update")
        locales = manifest.get("locales")
        if not isinstance(locales, dict) or not locales:
            raise ValueError("locales must contain the requested locales")
        self.file("evidence", "evidence.md")
        pending = manifest.get("pending", [])
        if not isinstance(pending, list) or any(not isinstance(x, str) or not x.strip() for x in pending):
            raise ValueError("pending must be a list of specific outstanding checks")
        self.pending.extend(pending)
        if version == 2:
            app = manifest.get("app", {})
            if not isinstance(app, dict) or any(not isinstance(v, str) for v in app.values()):
                raise ValueError("app must contain text fields")
            if scope == "full":
                for key in ("version", "bundle_id", "primary_category", "copyright"):
                    if not app.get(key, "").strip():
                        self.pending.append(f"app.{key} missing")
            if len(app.get("review_notes", "").encode("utf-8")) > 4000:
                self.error("app.review_notes", "maximum 4000 bytes")
        platforms = manifest.get("platforms", [])
        sizes = manifest.get("sizes", {})
        if not isinstance(sizes, dict) or not isinstance(platforms, list):
            raise ValueError("expected sizes object and platforms list")
        if scope != "copy":
            if not platforms or any(not isinstance(p, str) or p not in PROFILE for p in platforms):
                raise ValueError("choose supported screenshot platforms: iphone, ipad, watch, macos")
            if len(platforms) != len(set(platforms)):
                raise ValueError("duplicate platforms")
            for platform in platforms:
                size = sizes.get(platform)
                if not valid_size(size):
                    self.error(platform, "expected two positive integer dimensions")
                    continue
                normalized = tuple(sorted(size)) if platform in ("iphone", "ipad") else tuple(size)
                if normalized not in PROFILE[platform]:
                    self.error(platform, f"{size} outside kit primary-display profile (2026-12-29)")
        if scope == "full":
            icons = manifest.get("icons", {})
            if not isinstance(icons, dict):
                raise ValueError("icons must be an object")
            targets = {"ios" if p in ("iphone", "ipad") else p for p in platforms}
            if version == 2 and set(icons) != targets:
                self.error("icons", "declare only selected targets")
            for target in targets:
                icon = icons.get(target)
                if not isinstance(icon, dict) or not valid_size(icon.get("size")):
                    self.error(target, "provide icon file and size")
                    continue
                if target in ("ios", "macos") and icon["size"] != [1024, 1024]:
                    self.error(target, "expected 1024 × 1024 source")
                self.image(f"icons.{target}", icon.get("file"), icon["size"], alpha=target == "macos")
        for locale, fields in locales.items():
            if not re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*", locale) or not isinstance(fields, dict):
                self.error(locale, "invalid locale or fields object")
                continue
            if version == 2 and not isinstance(fields.get("aso", ""), str):
                self.error(locale, "aso must be plain text")
            if scope != "screenshots":
                if version == 2 and fields.get("copy_file") != f"copy/{locale}.md":
                    self.error(locale, "declare copy_file matching copy/<locale>.md")
                self.copy(locale, fields, release == "update")
            if scope != "copy":
                if version >= 1:
                    for key in ("raw", "editable"):
                        sources = fields.get(key)
                        if not isinstance(sources, list) or not sources:
                            self.error(f"{locale}.{key}", "list the source files")
                        else:
                            for source in sources:
                                if version == 2 and key == "raw":
                                    self.image(f"{locale}.{key}", source, None, alpha=True)
                                else:
                                    self.file(f"{locale}.{key}", source)
                shots = fields.get("screenshots")
                if version == 2:
                    for key in ("screenshots", "screenshot_sources"):
                        if not isinstance(fields.get(key), dict) or set(fields[key]) != set(platforms):
                            self.error(locale, f"{key} must match selected platforms")
                for platform in platforms:
                    files = shots.get(platform) if isinstance(shots, dict) else None
                    if not isinstance(files, list) or not 1 <= len(files) <= 10:
                        self.error(f"{locale}.{platform}", "provide 1–10 screenshots")
                        continue
                    if version == 2:
                        self.mapping(f"{locale}.{platform}", fields, platform, files)
                    seen = set()
                    for index, name in enumerate(files, 1):
                        label = f"{locale}.{platform}.{index}"
                        path = self.image(label, name, sizes.get(platform))
                        if path and version == 2:
                            digest = hashlib.sha256(path.read_bytes()).digest()
                            if digest in seen:
                                self.error(label, "duplicate screenshot in this set")
                            seen.add(digest)
            if scope == "full":
                self.artwork(locale, fields)
            if scope == "full" and ("poster" in fields or "poster_copy" in fields or "poster" in sizes):
                if not valid_size(sizes.get("poster")):
                    self.error("poster", "declare export dimensions")
                self.image(f"{locale}.poster", fields.get("poster"), sizes.get("poster"))
                poster = fields.get("poster_copy")
                if not isinstance(poster, dict):
                    self.error(locale, "poster_copy required for poster")
                else:
                    points = poster.get("highlights")
                    if not isinstance(points, list) or not 1 <= len(points) <= 3:
                        self.error(locale, "provide 1–3 poster highlights")
                        points = []
                    for value in [poster.get("headline"), poster.get("subheadline"), *points]:
                        if not isinstance(value, str) or not value.strip():
                            self.error(locale, "poster copy must contain text")
                    if not isinstance(poster.get("cta", ""), str):
                        self.error(locale, "poster CTA must be text")
        self.manual.append("Confirm claims, localization, live URLs and storefront applicability.")
        if "macos" in platforms and scope != "copy":
            self.manual.append("Confirm the Mac build icon, Xcode primary category, capture state and desktop privacy.")
        if scope == "full":
            self.manual.append("Compare header and search results with their respective previews for safe areas, crops and UI overlays.")
        else:
            self.manual.append("Partial scope only. Run full validation before release.")
        if scope != "copy":
            self.manual.append("Inspect real UI, source/build match, legibility and editable compositions.")


def valid_size(value):
    return isinstance(value, list) and len(value) == 2 and all(type(n) is int and n > 0 for n in value)


def main(manifest_path: Path) -> int:
    review = Review(manifest_path.parent)
    try:
        review.run(json.loads(manifest_path.read_text(encoding="utf-8")))
    except (OSError, ValueError, RecursionError) as exc:
        review.error("manifest or package", str(exc))
    for label, messages in [("ERROR", review.errors), ("PENDING", review.pending), ("REVIEW", review.manual)]:
        for message in messages:
            print(f"{label} {message}")
    if review.errors:
        return 1
    if review.pending:
        return 2
    print("PASS automated package checks")
    return 0


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    sys.exit(main(parser.parse_args().manifest))
