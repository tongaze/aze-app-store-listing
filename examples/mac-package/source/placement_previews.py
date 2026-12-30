"""Make separate, labeled review sheets from two finished placement exports."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def sheet(path, placement):
    with Image.open(path) as src:
        art = src.convert("RGB")
    w, h = art.size
    if placement == "header":
        if (w, h) != (3840, 1646):
            raise ValueError("Header requires 3840 x 1646")
        safe = (1097, 493, 2743, 1154)
    else:
        if not 1920 <= w <= 3840 or 2 * w != 3 * h:
            raise ValueError("Search results require 3:2 at width 1920 to 3840")
        safe = tuple(round(v * w / 3840) for v in (836, 765, 3004, 1795))

    overview = art.resize((768, round(h * 768 / w)), Image.Resampling.LANCZOS)
    outline = tuple(round(v * 768 / w) for v in safe)
    ImageDraw.Draw(overview).rectangle(outline, outline="#ff557c", width=3)
    crop = art.crop(safe)
    crop.thumbnail((360, 180), Image.Resampling.LANCZOS)
    review = Image.new("RGB", (800, overview.height + 276), "#15222c")
    draw = ImageDraw.Draw(review)
    font = ImageFont.load_default(size=18)
    draw.text((16, 12), f"SIMULATION  /  {placement.upper()}  /  safe area in pink",
              font=font, fill="white")
    review.paste(overview, (16, 44))
    draw.text((16, overview.height + 62), "Safe area at small scale", font=font, fill="white")
    review.paste(crop, (16, overview.height + 90))
    return review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("header", "search_results", "output_dir"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    outputs = [args.output_dir / name for name in ("header.png", "search-results.png")]
    for out in outputs:
        if any(out.resolve() == src.resolve() or (out.exists() and out.samefile(src))
               for src in (args.header, args.search_results)):
            parser.error("Use a separate directory for previews to preserve originals")
    reviews = [sheet(args.header, "header"), sheet(args.search_results, "search_results")]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for review, path in zip(reviews, outputs):
        review.save(path)


if __name__ == "__main__":
    main()
