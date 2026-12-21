# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "pillow>=10",
#   "ocrmac>=1.0; sys_platform == 'darwin'",
#   "pytesseract>=0.3.10",
# ]
# ///
"""Measure a poster image and compare it with reference posters.

It reads the text on each image and reports four numbers:
  words          all words found on the poster, plot labels included
  body_line_pct  height of a normal text line as a percent of the poster height
  text_area_pct  share of the poster covered by text boxes
  blank_pct      share of the poster that is plain background

Usage:
  uv run measure_poster.py --mine poster.png --refs ref_posters/ --out measures.json
  uv run measure_poster.py --refs ref_posters/ --out ref_measures.json   (targets only)
  uv run measure_poster.py --mine poster.png --grid 4x3            (where the words are)

--grid COLSxROWS prints the word count in each cell of your poster. Use it to find the
dense spots when the word count is high: it shows where to cut.

Render a PDF first:  pdftoppm -r 150 -singlefile -png poster.pdf poster
The text reader is Apple Vision on macOS and tesseract elsewhere (--engine picks one).
"""
import argparse
import json
import pathlib
import statistics as st
import sys
from collections import Counter

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def read_lines(im, engine):
    """Return (text, box_height_fraction, box_area_fraction, centre_x, centre_y_from_top), one per text line."""
    W, H = im.size
    if engine == "vision":
        from ocrmac import ocrmac
        ann = ocrmac.OCR(im, recognition_level="accurate", language_preference=["en-US"]).recognize()
        return [(t, b[3], b[2] * b[3], b[0] + b[2] / 2, 1 - (b[1] + b[3] / 2)) for t, c, b in ann if c > 0.3 and len(t.strip()) > 1]
    import pytesseract
    d = pytesseract.image_to_data(im, output_type=pytesseract.Output.DICT)
    groups = {}
    for i, word in enumerate(d["text"]):
        if not word.strip() or float(d["conf"][i]) < 30:
            continue
        key = (d["block_num"][i], d["par_num"][i], d["line_num"][i])
        g = groups.setdefault(key, {"words": [], "x0": 1e9, "y0": 1e9, "x1": 0, "y1": 0})
        g["words"].append(word)
        g["x0"], g["y0"] = min(g["x0"], d["left"][i]), min(g["y0"], d["top"][i])
        g["x1"] = max(g["x1"], d["left"][i] + d["width"][i])
        g["y1"] = max(g["y1"], d["top"][i] + d["height"][i])
    return [(" ".join(g["words"]), (g["y1"] - g["y0"]) / H, (g["x1"] - g["x0"]) * (g["y1"] - g["y0"]) / (W * H),
             (g["x0"] + g["x1"]) / 2 / W, (g["y0"] + g["y1"]) / 2 / H)
            for g in groups.values() if len(" ".join(g["words"])) > 1]


def measure(path, engine, grid=None):
    im = Image.open(path).convert("RGB")
    W, H = im.size
    if max(W, H) > 6000:  # the text reader gets slow and less stable on huge images
        s = 6000 / max(W, H)
        im = im.resize((int(W * s), int(H * s)), Image.LANCZOS)
        W, H = im.size
    lines = read_lines(im, engine)
    body = sorted(l[1] for l in lines if len(l[0].split()) >= 4)
    small = im.resize((400, max(1, int(400 * H / W))), Image.BILINEAR)
    px = list(small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata())
    bg = Counter((r // 16, g // 16, b // 16) for r, g, b in px).most_common(1)[0][0]
    blank = sum(1 for r, g, b in px if abs(r // 16 - bg[0]) <= 1 and abs(g // 16 - bg[1]) <= 1 and abs(b // 16 - bg[2]) <= 1)
    cells = None
    if grid:
        cols, rows = grid
        cells = [[0] * cols for _ in range(rows)]
        for l in lines:
            cells[min(rows - 1, max(0, int(l[4] * rows)))][min(cols - 1, max(0, int(l[3] * cols)))] += len(l[0].split())
    return {
        "name": pathlib.Path(path).stem,
        "aspect": round(W / H, 2),
        "words": sum(len(l[0].split()) for l in lines),
        "lines": len(lines),
        "body_line_pct": round(100 * st.median(body), 2) if body else 0.0,
        "text_area_pct": round(100 * sum(l[2] for l in lines), 1),
        "blank_pct": round(100 * blank / len(px), 1),
        **({"grid_words": cells} if cells else {}),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mine", help="your poster image")
    ap.add_argument("--refs", help="folder of reference poster images")
    ap.add_argument("--out", help="write all rows to this JSON file")
    ap.add_argument("--engine", choices=["auto", "vision", "tesseract"], default="auto")
    ap.add_argument("--grid", metavar="COLSxROWS", help="print the word count per cell of your poster, for example 4x3")
    a = ap.parse_args()
    grid = tuple(int(v) for v in a.grid.lower().split("x")) if a.grid else None
    if not a.mine and not a.refs:
        ap.error("give --mine, --refs, or both")
    engine = a.engine if a.engine != "auto" else ("vision" if sys.platform == "darwin" else "tesseract")

    rows = {"engine": engine, "mine": None, "refs": []}
    if a.refs:
        for f in sorted(pathlib.Path(a.refs).iterdir()):
            if f.suffix.lower() in EXTS:
                rows["refs"].append(measure(f, engine))
                print({k: v for k, v in rows["refs"][-1].items()})
    if a.mine:
        rows["mine"] = measure(a.mine, engine, grid)
        print("MINE", {k: v for k, v in rows["mine"].items() if k != "grid_words"})
        if grid:
            cells = rows["mine"]["grid_words"]
            mean = sum(map(sum, cells)) / (grid[0] * grid[1])
            print(f"\nWords per cell ({grid[0]} columns x {grid[1]} rows, top row first). Mean {mean:.0f}. A cell marked * holds 1.5 times the mean or more:")
            for r in cells:
                print("  " + "".join(f"{v:>6}{'*' if v >= 1.5 * mean else ' '}" for v in r))

    keys = ("words", "body_line_pct", "text_area_pct", "blank_pct")
    if rows["refs"]:
        n = len(rows["refs"])
        have = rows["mine"] is not None
        print(f"\n{'measure':<15}" + (f"{'mine':>9}" if have else "") + f"{'ref median':>12}{'ref min':>9}{'ref max':>9}" + ("  verdict" if have else ""))
        summary = {}
        for k in keys:
            v = sorted(r[k] for r in rows["refs"])
            med, lo, hi = st.median(v), v[0], v[-1]
            line = f"{k:<15}"
            summary[k] = {"ref_median": med, "ref_min": lo, "ref_max": hi}
            if have:
                mine = rows["mine"][k]
                below = sum(1 for x in v if x < mine)
                verdict = "inside the range" if lo <= mine <= hi else ("above the range" if mine > hi else "below the range")
                # one unusual reference can set the min or max, so also say where mine ranks
                verdict += f", higher than {below} of {n}"
                summary[k].update({"mine": mine, "verdict": verdict, "higher_than": below, "of": n})
                line += f"{mine:>9}"
            line += f"{med:>12}{lo:>9}{hi:>9}" + (f"  {summary[k]['verdict']}" if have else "")
            print(line)
        rows["summary"] = summary
        print(f"\n{n} reference posters, text reader: {engine}")
        if n < 5:
            print("WARNING: fewer than 5 references. The range is unstable.")
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(rows, indent=1))
        print("wrote", a.out)


if __name__ == "__main__":
    main()
