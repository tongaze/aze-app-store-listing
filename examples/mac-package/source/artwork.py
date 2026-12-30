"""Pocket Plot demo artwork. Draw both placements locally with editable geometry."""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
INK = "#143f35"
MINT = "#a3e7a7"
SKY = "#d6f2ed"
GOLD = "#ffcc64"


def sprig(draw, x, y, unit, color):
    def box(a, b, c, d):
        return (x + a * unit, y + b * unit, x + c * unit, y + d * unit)

    draw.line(box(0, -1, 0, 2), fill=color, width=unit // 6)
    draw.chord(box(-2, -1, 0, 1), 180, 360, fill=color)
    draw.chord(box(0, 0, 2, 2), 180, 360, fill=color)
    draw.chord(box(-2, -1, 0, 1), 0, 90, fill=color)
    draw.chord(box(0, 0, 2, 2), 90, 180, fill=color)
    draw.ellipse(box(-0.56, -2, 0.56, -0.5), fill=color)


def export():
    art = ROOT / "art"
    art.mkdir(exist_ok=True)
    header = Image.new("RGB", (3840, 1646), INK)
    d = ImageDraw.Draw(header)
    for i in range(-4, 5):
        x = 1920 + 520 * i
        d.ellipse((x - 248, 575, x + 248, 1071), fill=[GOLD, MINT, SKY][i % 3])
        sprig(d, x, 823, 84, INK)
    header.save(art / "header.png")

    search = Image.new("RGB", (1920, 1280), SKY)
    d = ImageDraw.Draw(search)
    d.ellipse((600, 280, 1320, 1000), fill=INK)
    d.ellipse((1040, 436, 1160, 556), fill=GOLD)
    sprig(d, 960, 640, 114, MINT)
    search.save(art / "search-results.png")


if __name__ == "__main__":
    export()
