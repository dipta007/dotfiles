# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.65.2", "pillow>=10"]
# ///
"""Build the printable talking-points PDF from a markdown script and a route map.

Usage:
  uv run build_talk.py talking_points.md --route route.png --out talking_points.pdf
  uv run build_talk.py talking_points.md --route route.png --out talking_points.pdf \
      --poster poster.png --stops stops.json            (adds a close-up for each stop)

With --poster and --stops, each stop in the script gets a small close-up of the poster
around its spot, with a ring on the exact place to point. The presenter then sees the
spot next to the words, without looking back at the map. stops.json is the same file
that route_map.py uses. An optional "zoom" per stop sets how much of the poster width
the close-up shows (default 0.24; use a larger value for a wide target such as a whole
chart). The ring sits on "to" when a stop has one, otherwise on its x and y.
  uv run build_talk.py talking_points.md --route route.png --out talk.pdf --size a4 --wpm 170

The markdown must follow assets/templates/talking_points.md. Its sections:
  # <title>, an optional lead line, then
  ## Path                  one paragraph that describes the walking path
  ## The script            table: Stop | Point at | Say | Time
  ## If you only have 20 seconds    a "Point at:" line and a quoted paragraph
  ## Words to explain if they ask   table: Word | Plain meaning          (optional)
  ## Likely questions      table: Question | Point at | Short answer     (optional)
  ## Delivery tips         bullet list                                    (optional)

Any other "## " section (for example "## Notes for editing") is kept in the markdown
and left out of the PDF. The script names the sections it left out.

The script counts the spoken words and prints the time at the given pace, so the
"2.5 minutes" promise is checked, not guessed. It also checks each stop's written
time against its own word count, and counts the 20-second version.

It writes an .html file next to the PDF. That file is only the print source. It uses
absolute paths, so it stops working when moved. Share the PDF, not the HTML.
"""
import argparse
import html
import json
import pathlib
import re
import sys

from playwright.sync_api import sync_playwright

KIT = pathlib.Path(__file__).resolve().parents[1] / "assets"
SIZES = {"letter": "8.5in 11in", "a4": "210mm 297mm"}


def esc(t):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(t, quote=False))


def section(md, title, required=True):
    m = re.search(r"^## " + re.escape(title) + r"[ \t]*\n(.*?)(?=^## |\Z)", md, flags=re.S | re.M)
    if not m:
        if required:
            raise SystemExit(f"missing section '## {title}' in the markdown")
        return ""
    return m.group(1).strip()


def table(block):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in block.split("\n") if l.lstrip().startswith("|")]
    return [r for r in rows[2:] if any(r)] if len(rows) > 2 else []


def closeups(poster, stops, folder, color):
    """Write one cropped image per stop and return their paths."""
    from PIL import Image, ImageDraw
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(poster).convert("RGB")
    rgb = tuple(int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for k, s in enumerate(stops, 1):
        t = s.get("to", s)
        w = round(im.width * float(s.get("zoom", 0.24)))
        h = round(w * 2 / 3)
        x0 = min(max(0, round(t["x"] * im.width - w / 2)), max(0, im.width - w))
        y0 = min(max(0, round(t["y"] * im.height - h / 2)), max(0, im.height - h))
        crop = im.crop((x0, y0, min(im.width, x0 + w), min(im.height, y0 + h)))
        crop = crop.resize((900, round(crop.height * 900 / crop.width)), Image.LANCZOS)
        d = ImageDraw.Draw(crop, "RGBA")
        cx, cy = (t["x"] * im.width - x0) * 900 / w, (t["y"] * im.height - y0) * 900 / w
        r = 58
        d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], outline=(255, 255, 255, 230), width=5)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgb + (255,), width=9)
        path = folder / f"stop_{k}.png"
        crop.save(path)
        paths.append(path)
    return paths


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("markdown")
    ap.add_argument("--route", required=True, help="route map image from route_map.py")
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", default="letter", choices=sorted(SIZES))
    ap.add_argument("--wpm", type=int, default=140, help="speaking pace used for the time estimate (default 140)")
    ap.add_argument("--target-seconds", type=int, help="fail when the estimate is more than 10 percent over this")
    ap.add_argument("--poster", help="poster image, for a close-up at each stop (needs --stops)")
    ap.add_argument("--stops", help="the stops.json used for the route map (needs --poster)")
    ap.add_argument("--color", default="#D81B60", help="ring color of the close-ups; use the route map's marker color")
    a = ap.parse_args()

    md = pathlib.Path(a.markdown).read_text()
    title = re.search(r"^# (.+)$", md, flags=re.M).group(1).strip()
    intro = md.split("\n## ")[0].split("\n", 1)[1] if "\n## " in md else ""
    head = next((q.strip() for q in intro.split("\n\n") if q.strip() and not q.strip().startswith("![")), "")
    stops = table(section(md, "The script"))
    if not stops or any(len(s) < 4 for s in stops):
        raise SystemExit("'## The script' needs a table with 4 columns: Stop | Point at | Say | Time")
    spoken = sum(len(s[2].split()) for s in stops)
    seconds = round(spoken * 60 / a.wpm)
    quick = section(md, "If you only have 20 seconds")
    m = re.search(r"^\**point at\**:?\**\s*(.+)$", quick, flags=re.I | re.M)
    quick_point = m.group(1).strip() if m else ""
    quick_say = " ".join(l[1:].strip() for l in quick.split("\n") if l.startswith(">"))
    words = table(section(md, "Words to explain if they ask", required=False))
    qs = table(section(md, "Likely questions", required=False))
    tips = [l[2:] for l in section(md, "Delivery tips", required=False).split("\n") if l.startswith("- ")]
    path = section(md, "Path", required=False)
    known = {"Path", "The script", "If you only have 20 seconds", "Words to explain if they ask", "Likely questions", "Delivery tips"}
    left_out = [t.strip() for t in re.findall(r"^## (.+)$", md, flags=re.M) if t.strip() not in known]
    for k, s in enumerate(stops, 1):
        m = re.search(r"(\d+)", s[3])
        est = len(s[2].split()) * 60 / a.wpm
        if m and abs(int(m.group(1)) - est) > max(4, 0.3 * est):
            print(f"[WARN] stop {k}: the Time column says {m.group(1)} s, but {len(s[2].split())} words take about {est:.0f} s at {a.wpm} wpm")
    quick_words = len(quick_say.split())

    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    shots = []
    if bool(a.poster) != bool(a.stops):
        ap.error("--poster and --stops go together")
    if a.poster:
        marks = json.loads(pathlib.Path(a.stops).read_text())
        if len(marks) != len(stops):
            raise SystemExit(f"stops.json has {len(marks)} stops, but the script table has {len(stops)}. They must match, in the same order.")
        shots = closeups(a.poster, marks, out.parent / (out.stem + "_closeups"), a.color)

    def card(k, s):
        shot = f'<img class="shot" src="{shots[k - 1].resolve().as_uri()}" alt="Close-up of the poster at stop {k}">' if shots else ""
        return (f'<div class="stop{" has-shot" if shots else ""}"><div class="n">{re.sub(r"[^0-9]", "", s[0]) or k}</div>'
                f'<div><div class="point"><span>Point at</span> {esc(s[1])}</div><div class="say">{esc(s[2])}</div></div>'
                f'<div class="side">{shot}<div class="t">{esc(s[3])}</div></div></div>')
    cards = "".join(card(k, s) for k, s in enumerate(stops, 1))
    def tbl(cls, heads, rows):
        if not rows:
            return ""
        return f'<table class="{cls}"><tr>{"".join(f"<th>{h}</th>" for h in heads)}</tr>' + "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>"

    route = pathlib.Path(a.route).resolve()
    css = re.sub(r"/\*.*?\*/", "", (KIT / "sheet.css").read_text(), flags=re.S).replace('url("fonts/', f'url("{(KIT / "fonts").as_uri()}/')
    css = re.sub(r"@page\s*\{[^}]*\}", f"@page {{ size: {SIZES[a.size]}; margin: 12mm 13mm 11mm; }}", css, count=1)
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{css}
html, body {{ width: auto; height: auto; }} body {{ display: block; padding: 0; font-size: 10.5pt; line-height: 1.4; }}
</style></head><body class="talk">
<h1>{esc(title)}</h1>{f'<div class="lead">{esc(head)}</div>' if head else ''}
<img class="map" src="{route.as_uri()}" alt="The poster with numbered talk stops">
{f'<div class="path"><b>Path:</b> {esc(path)}</div>' if path else ''}
<h2>The script</h2>{cards}
<div class="total">{spoken} spoken words. About {seconds} seconds at {a.wpm} words per minute, plus a few seconds of pointing.</div>
<h2>If you only have 20 seconds</h2>{f'<div class="point"><span>Point at</span> {esc(quick_point)}</div>' if quick_point else ''}<div class="quick">{esc(quick_say)}</div>
{'<h2>Words to explain if they ask</h2>' + tbl("words", ["Word", "Plain meaning"], words) if words else ''}
{'<h2>Likely questions</h2>' + tbl("qs", ["Question", "Point at", "Short answer"], qs) if qs else ''}
{'<h2>Delivery tips</h2><ul>' + "".join(f"<li>{esc(t)}</li>" for t in tips) + '</ul>' if tips else ''}
</body></html>'''
    src = out.with_suffix(".html")
    src.write_text(page)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(src.resolve().as_uri())
        pg.wait_for_timeout(800)
        pg.pdf(path=str(out), prefer_css_page_size=True, print_background=True)
        b.close()
    print(f"stops {len(stops)} | spoken words {spoken} | about {seconds} s at {a.wpm} wpm | words {len(words)} | questions {len(qs)} | tips {len(tips)}")
    print(f"short version: {quick_words} words, about {round(quick_words * 60 / a.wpm)} s at {a.wpm} wpm")
    if left_out:
        print(f"sections kept in the markdown but not printed: {left_out}")
    print("wrote", out, "and", src)
    if a.target_seconds and seconds > a.target_seconds * 1.1:
        print(f"[FAIL] the script is about {seconds} s, more than 10 percent over the {a.target_seconds} s target. Cut words.")
        sys.exit(1)


if __name__ == "__main__":
    main()
