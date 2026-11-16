# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.65.2"]
# ///
"""Start a print sheet from a template, and turn sheet HTML into a PDF.

  uv run build_sheet.py init side_sheet handout/budget.html
      Copies the template and a `kit/` folder (shared style and fonts) next to it.
      Templates: side_sheet.

  uv run build_sheet.py pdf handout/budget.html out/budget_Letter.pdf
      Renders the PDF at the size of the page's `@page` rule and checks that the
      content fits on ONE page. It prints how many pixels overflow, so you know how
      much to cut. Use --pages any for a document that may run over several pages.
      On success it prints the free space left, so you know how much room remains.

  uv run build_sheet.py pdf handout/budget.html out/budget_Letter.pdf --data summary.json
      Fills numbers into the sheet from a JSON file. Every element with a
      data-k attribute gets the value of that key: <span data-k="mean_a"></span>.
      Use it for every number a plot script computed, so the sheet text and the
      plot can never disagree.

A browser print engine silently pushes overflow onto a second page. A sheet pinned
beside a poster must be one page, so this check fails loudly instead.
"""
import argparse
import json
import pathlib
import re
import shutil
import sys

KIT = pathlib.Path(__file__).resolve().parents[1] / "assets"
UNIT_PX = {"in": 96.0, "mm": 96.0 / 25.4, "cm": 960.0 / 25.4, "pt": 96.0 / 72.0, "px": 1.0}


def page_px(text):
    text = re.sub(r"/\*.*?\*/|<!--.*?-->", "", text, flags=re.S)
    m = re.search(r"@page\s*\{[^}]*size:\s*([\d.]+)(in|mm|cm|pt|px)\s+([\d.]+)(in|mm|cm|pt|px)", text)
    if not m:
        raise SystemExit("no '@page { size: W H }' rule in the HTML or its kit/sheet.css. Add one, for example: @page { size: 8.5in 11in; margin: 0; }")
    return round(float(m.group(1)) * UNIT_PX[m.group(2)]), round(float(m.group(3)) * UNIT_PX[m.group(4)])


def init(template, dest):
    src = KIT / "templates" / f"{template}.html"
    if not src.exists():
        raise SystemExit(f"no template '{template}'. Available: {sorted(p.stem for p in (KIT / 'templates').glob('*.html'))}")
    dest = pathlib.Path(dest)
    if dest.exists():
        raise SystemExit(f"{dest} already exists. Not overwriting it.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    kit = dest.parent / "kit"
    (kit / "fonts").mkdir(parents=True, exist_ok=True)
    shutil.copy(KIT / "sheet.css", kit / "sheet.css")
    for f in (KIT / "fonts").glob("*.woff2"):
        shutil.copy(f, kit / "fonts" / f.name)
    shutil.copy(src, dest)
    print(f"wrote {dest} and {kit}/ . Fill every TODO, then run: build_sheet.py pdf {dest} <out.pdf>")


def pdf(html, out, pages, settle_ms, data=None):
    from playwright.sync_api import sync_playwright
    src = pathlib.Path(html).resolve()
    text = src.read_text()
    css = src.parent / "kit" / "sheet.css"
    w, h = page_px(text if "@page" in text else css.read_text() if css.exists() else text)
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto(src.as_uri())
        pg.wait_for_timeout(settle_ms)
        missing = []
        if data:
            values = json.loads(pathlib.Path(data).read_text())
            missing = pg.evaluate("""(v) => { const miss = []; document.querySelectorAll('[data-k]').forEach(e => {
                const k = e.getAttribute('data-k'); if (k in v) e.textContent = String(v[k]); else miss.push(k); }); return miss; }""", values)
        tall = pg.evaluate("() => document.documentElement.scrollHeight")
        # natural height of the content when the page box does not stretch it
        natural = pg.evaluate("""() => { const h = document.documentElement, b = document.body, s = [h.style.height, b.style.height];
            h.style.height = 'auto'; b.style.height = 'auto'; const n = Math.ceil(b.getBoundingClientRect().height);
            h.style.height = s[0]; b.style.height = s[1]; return n; }""")
        todo = pg.evaluate("() => (document.body.innerText.match(/TODO/g) || []).length")
        broken = pg.evaluate("() => [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.getAttribute('src'))")
        pg.pdf(path=str(out), prefer_css_page_size=True, print_background=True)
        b.close()
    ok = True
    print(f"page {w} x {h} px | content height {tall} px")
    if pages == "1" and tall > h:
        ok = False
        print(f"[FAIL] content is {tall - h} px taller than one page. Cut text or reduce sizes, then rebuild.")
    elif pages == "1":
        print(f"[PASS] fits on one page. Free space: {max(0, h - natural)} px of {h} px.")
    if missing:
        ok = False
        print(f"[FAIL] data-k keys with no value in the data file: {sorted(set(missing))}")
    if todo:
        ok = False
        print(f"[FAIL] {todo} unfilled TODO marker(s) are visible on the sheet")
    if broken:
        ok = False
        print(f"[FAIL] images that did not load: {broken}")
    print("wrote", out)
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("template")
    i.add_argument("dest")
    q = sub.add_parser("pdf")
    q.add_argument("html")
    q.add_argument("out")
    q.add_argument("--pages", default="1", choices=["1", "any"])
    q.add_argument("--settle-ms", type=int, default=900)
    q.add_argument("--data", help="JSON file whose values fill the elements that carry a data-k attribute")
    a = ap.parse_args()
    init(a.template, a.dest) if a.cmd == "init" else pdf(a.html, a.out, a.pages, a.settle_ms, a.data)


if __name__ == "__main__":
    main()
