"""Validate and copy a portable v2 handoff into a NEW directory. No network."""
import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

# Support python -I without loading modules from the package being processed.
SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
from validate_release import Review, LIMITS


def check(root):
    path = root / "manifest.json"
    if path.is_symlink():
        raise ValueError("Use a regular manifest.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    review = Review(root)
    review.run(data)
    if review.errors:
        raise ValueError("\nERROR ".join(review.errors))
    if data.get("schema_version") != 2:
        raise ValueError("Use schema_version 2 with explicit source mappings for delivery")
    return data, review


def archive(root, dest, names, archived_page=None):
    with ZipFile(root / dest, "x", compression=ZIP_DEFLATED, compresslevel=1) as out:
        for name in names:
            out.write(root / name, name)
        if archived_page:
            out.writestr("index.html", archived_page)
    with ZipFile(root / dest) as saved:
        if saved.testzip() or saved.namelist() != list(names) + (["index.html"] if archived_page else []):
            raise ValueError(f"Failed ZIP verification: {dest}")


def download_source(root, name, index):
    # Browsers can ignore <a download> across opaque file: origins. Load the
    # exact bytes only when requested, without fetch(), a server or a canvas.
    path = f"downloads/bytes-{index}.js"
    with (root / name).open("rb") as source, (root / path).open("xb") as out:
        out.write(b"receive([\n")
        while True:
            chunk = source.read(384 * 1024)
            if not chunk:
                break
            out.write(b'"' + base64.b64encode(chunk) + b'",\n')
        out.write(b"]);\n")
    return path


def render(root, data, review):
    groups = {}
    downloads = root / "downloads"
    downloads.mkdir()
    if data["scope"] != "copy":
        for lang, fields in data["locales"].items():
            groups[lang] = {}
            for platform in data["platforms"]:
                group = groups[lang][platform] = {}
                for kind in ("final", "raw"):
                    names = [row[kind] for row in fields["screenshot_sources"][platform]]
                    dest = f"downloads/{lang}-{platform}-{kind}.zip"
                    archive(root, dest, list(dict.fromkeys(names)))
                    group[kind] = dest
    names = sorted(review.files | {"manifest.json"} |
                   {p.relative_to(root).as_posix() for p in downloads.glob("*.zip")})
    sources = {name: download_source(root, name, i) for i, name in enumerate(names)}
    template = (SKILL / "assets/review.html").read_text(encoding="utf-8")
    payload = dict(manifest=data, limits=LIMITS, review=review.manual, pending=review.pending,
                   files=sorted(review.files), groups=groups, sources=sources)
    # Embed inert JSON. file:// origins cannot reliably fetch a sibling manifest.
    def page(archived):
        encoded = json.dumps(dict(payload, archived=archived), ensure_ascii=False, allow_nan=False)
        return template.replace("__DATA__", encoded.replace("<", "\\u003c"))

    release = "downloads/release.zip"
    archive(root, release, names + list(sources.values()), page(True))
    sources[release] = download_source(root, release, len(names))
    (root / "index.html").write_text(page(False), encoding="utf-8")


def build(manifest, output):
    if manifest.name != "manifest.json":
        raise ValueError("Expected manifest.json")
    source = manifest.parent.resolve()
    output = output.absolute()
    if os.path.lexists(output):
        raise ValueError("Choose a new delivery directory to preserve existing files")
    data, review = check(source)
    reserved = {"downloads", "index.html", "manifest.json"}
    for name in review.files:
        if Path(name).parts[0].casefold() in reserved:
            raise ValueError(f"Reserved path: {name}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        root = Path(temp) / "delivery"
        root.mkdir()
        for name in sorted(review.files | {"manifest.json"}):
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                raise ValueError(f"Path collision: {name}")
            shutil.copyfile(source / name, dest)
        saved, verified = check(root)
        if saved != data or verified.files != review.files:
            raise ValueError("Package changed while copying")
        render(root, saved, verified)
        # Verify the exact delivered archive after extraction, including raw inputs.
        unpacked = Path(temp) / "unpacked"
        with ZipFile(root / "downloads/release.zip") as package:
            package.extractall(unpacked)
        check(unpacked)
        root.rename(output)
    for item in verified.manual:
        print("REVIEW", item)
    for item in verified.pending:
        print("PENDING", item)
    print("OPEN", output / "index.html")
    return 2 if verified.pending else 0


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path, help="new folder for the portable review and downloads")
    args = parser.parse_args()
    try:
        sys.exit(build(args.manifest, args.output))
    except (ValueError, OSError, RecursionError) as exc:
        sys.exit(f"ERROR {exc}")
