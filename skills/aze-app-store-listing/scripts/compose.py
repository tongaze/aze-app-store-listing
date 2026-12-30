"""Place a real screenshot in an editable headline-and-device composition."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps


def watch_canvas(shot, layout, font_path):
    """Draw the case outside the capture, leaving all UI pixels in view."""
    width, height = (3 * v for v in shot.size)
    ramp = Image.linear_gradient("L").resize((width, height))
    canvas = ImageOps.colorize(ramp, layout["background"], layout.get("bottom", layout["background"]))
    draw = ImageDraw.Draw(canvas)
    rim = round(width * .046)
    y = round(layout["screen_top"] * height)
    bounds = (round(width * layout["screen_width"]), height - y - rim - round(height * .02))
    if bounds[0] > width * .78 or min(bounds) <= 0:
        raise ValueError("Watch frame exceeds the canvas")
    screen = ImageOps.contain(shot, bounds, Image.Resampling.LANCZOS)
    x = (width - screen.width) // 2
    baseline = round(height * layout["headline_top"])
    rows = [(layout["headline"], layout["font_fraction"], layout["foreground"])]
    if layout.get("subheadline"):
        rows.append((layout["subheadline"], layout["subtitle_fraction"], layout["secondary"]))
    for label, fraction, color in rows:
        font = ImageFont.truetype(str(font_path), round(width * fraction), index=layout.get("font_index", 0))
        left, top, right, bottom = draw.multiline_textbbox((0, 0), label, font=font, align="center")
        if right - left > .92 * width or baseline < 0 or baseline + bottom - top >= y - rim:
            raise ValueError("Watch title exceeds margins. Shorten it or reduce its font size.")
        draw.multiline_text(((width - right - left) // 2, baseline - top), label,
                            fill=color, font=font, align="center")
        baseline += bottom - top + round(height * .018)
    edge = x + screen.width + rim
    crown = y + screen.height // 5
    draw.rounded_rectangle((edge - rim, crown, edge + rim // 2, crown + rim * 3),
                           radius=rim // 3, fill=layout["frame"])
    draw.rounded_rectangle((x - rim, y - rim, edge, y + screen.height + rim),
                           radius=round(2.25 * rim), fill="#080a0d", outline=layout["frame"], width=rim // 3)
    canvas.paste(screen, (x, y))
    return canvas.resize(shot.size, Image.Resampling.LANCZOS)


def render(source, destination, layout, font_path):
    if destination.exists() and source.samefile(destination):
        raise ValueError("Choose a destination separate from the raw capture")
    with Image.open(source) as raw:
        if layout.get("device") == "macos":
            flat = Image.new("RGBA", raw.size, layout["background"])
            flat.alpha_composite(raw.convert("RGBA"))
            shot = flat.convert("RGB")
        else:
            shot = raw.convert("RGB")
    if layout.get("device") == "watch":
        result = watch_canvas(shot, layout, font_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        result.save(destination)
        return
    mac = layout.get("device") == "macos"
    width, height = layout["canvas"] if mac else shot.size
    canvas = Image.new("RGB", (width, height), layout["background"])
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(str(font_path), round(width * layout["font_fraction"]), index=layout.get("font_index", 0))
    headline = layout["headline"]
    top = round(height * layout["headline_top"])
    box = draw.multiline_textbbox((0, 0), headline, font=font, align="center")
    if box[2] - box[0] > width * .92 or top + box[3] > height * layout["screen_top"]:
        raise ValueError("Headline overlaps the screen or margins. Edit line breaks or font size.")
    draw.multiline_text(((width - (box[2] - box[0])) / 2, top), headline,
                        font=font, fill=layout["foreground"], align="center")
    screen_y = round(height * layout["screen_top"])
    bounds = (round(width * layout["screen_width"]), round(height * .96) - screen_y)
    shot = ImageOps.contain(shot, bounds, Image.Resampling.LANCZOS)
    x = (width - shot.width) // 2
    border = max(2, round(width * (.003 if mac else .013)))
    if x < border or screen_y - border < top + box[3] or top < 0:
        raise ValueError("Frame or title exceeds margins")
    draw.rounded_rectangle((x-border, screen_y-border, x+shot.width+border, screen_y+shot.height+border),
                           radius=border, fill=layout["frame"])
    canvas.paste(shot, (x, screen_y))
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(destination)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "destination", "layout", "font"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not args.font.is_file():
        parser.error("Pass the path to an installed .ttf, .otf or .ttc font file")
    render(args.source, args.destination, json.loads(args.layout.read_text(encoding="utf-8-sig")), args.font)
