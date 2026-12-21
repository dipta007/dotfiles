# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10"]
# ///
"""Draw numbered talk stops on a poster image, for the talking-points sheet.

Two steps:
  1. uv run route_map.py poster.png --grid grid.png
     Writes the poster with a labelled 10 x 10 grid. Look at it to read where each
     stop should sit, as fractions of the width (x) and the height (y).
     For a small target, zoom in: add --region x0,y0,x1,y1 (fractions of the poster).
     The grid labels stay in whole-poster fractions.
  2. uv run route_map.py poster.png --stops stops.json --out route.png
     stops.json is a list in talk order: [{"x": 0.12, "y": 0.30}, {"x": 0.12, "y": 0.62}, ...]
     Optional keys per stop:
       "n"   the printed number, when it differs from the position in the list
       "r"   marker size as a multiplier, for example 0.7 for a small target
       "to"  {"x": .., "y": ..}: draw a thin leader from the marker to this exact spot,
             so the marker can sit beside a small target without covering it

The stops are joined by a thin line in talk order, so the listener's path is visible.
Use --no-line when that line would cross a figure and hurt its reading.
"""
import argparse
import json
import pathlib

from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
FONTS = ("/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")


def font(size):
    for cand in FONTS:
        try:
            return ImageFont.truetype(cand, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def load(path, width):
    im = Image.open(path).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return im


def grid(im, out, region):
    x0, y0, x1, y1 = region
    d = ImageDraw.Draw(im, "RGBA")
    f = font(max(14, im.width // 90))
    digits = 1 if (x1 - x0) > 0.5 else 2
    for i in range(1, 10):
        x, y = im.width * i / 10, im.height * i / 10
        d.line([(x, 0), (x, im.height)], fill=(216, 27, 96, 150), width=2)
        d.line([(0, y), (im.width, y)], fill=(216, 27, 96, 150), width=2)
        d.text((x + 4, 4), f"x {x0 + (x1 - x0) * i / 10:.{digits}f}", font=f, fill=(216, 27, 96, 255))
        d.text((4, y + 4), f"y {y0 + (y1 - y0) * i / 10:.{digits}f}", font=f, fill=(216, 27, 96, 255))
    im.save(out)
    print("wrote", out, im.size, "| region", region)


def route(im, stops, out, color, radius_frac, line):
    d = ImageDraw.Draw(im, "RGBA")
    base = max(12, round(im.width * radius_frac))
    pts = [(s["x"] * im.width, s["y"] * im.height) for s in stops]
    rgb = tuple(int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    if line and len(pts) > 1:
        d.line(pts, fill=rgb + (110,), width=max(3, base // 5), joint="curve")
    for k, (s, (x, y)) in enumerate(zip(stops, pts), 1):
        r = max(8, round(base * s.get("r", 1)))
        if "to" in s:
            tx, ty = s["to"]["x"] * im.width, s["to"]["y"] * im.height
            d.line([(x, y), (tx, ty)], fill=rgb + (255,), width=max(3, base // 5))
            d.ellipse([tx - base // 4, ty - base // 4, tx + base // 4, ty + base // 4], fill=rgb + (255,))
        d.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=(255, 255, 255, 255))
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgb + (255,))
        d.text((x, y), str(s.get("n", k)), font=font(round(r * 1.25)), fill=(255, 255, 255, 255), anchor="mm")
    im.save(out)
    print("wrote", out, im.size, "| stops", len(stops))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--grid", metavar="OUT", help="write a grid overlay for reading coordinates")
    ap.add_argument("--stops", help="JSON file with the stops in talk order")
    ap.add_argument("--out", help="output image for --stops")
    ap.add_argument("--width", type=int, default=2400, help="output width in pixels (default 2400)")
    ap.add_argument("--color", default="#D81B60", help="marker color; pick one the poster does not use")
    ap.add_argument("--radius", type=float, default=0.0125, help="marker radius as a share of the width")
    ap.add_argument("--region", default="0,0,1,1", help="with --grid: zoom into x0,y0,x1,y1 (fractions of the poster)")
    ap.add_argument("--no-line", action="store_true", help="do not join the stops with a line")
    a = ap.parse_args()
    if a.grid:
        region = tuple(float(v) for v in a.region.split(","))
        if len(region) != 4 or not (0 <= region[0] < region[2] <= 1 and 0 <= region[1] < region[3] <= 1):
            ap.error("--region needs x0,y0,x1,y1 with 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1")
        full = Image.open(a.image).convert("RGB")
        crop = full.crop((round(region[0] * full.width), round(region[1] * full.height), round(region[2] * full.width), round(region[3] * full.height)))
        if crop.width > a.width:
            crop = crop.resize((a.width, round(crop.height * a.width / crop.width)), Image.LANCZOS)
        grid(crop, a.grid, region)
        return
    im = load(a.image, a.width)
    if a.stops and a.out:
        stops = json.loads(pathlib.Path(a.stops).read_text())
        bad = [s for s in stops if not (0 <= s["x"] <= 1 and 0 <= s["y"] <= 1)]
        if bad:
            raise SystemExit(f"x and y must be fractions between 0 and 1: {bad}")
        route(im, stops, a.out, a.color, a.radius, not a.no_line)
    else:
        ap.error("give --grid OUT, or both --stops and --out")


if __name__ == "__main__":
    main()
