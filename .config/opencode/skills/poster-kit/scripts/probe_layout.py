# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright==1.65.2"]
# ///
"""Print the height of the header, the banner, and every card of a posterly poster.

Use it when posterly's `measure` stops early with "content extends past the canvas".
That message gives no per-card numbers, so you cannot tell which column is too tall.
This probe prints them in the same print-emulated layout that posterly measures.

Usage:
  uv run probe_layout.py poster.html

It reads the page size from the `@page { size: W H }` rule and the elements from
their `data-measure-role` attributes. Math is served from posterly's bundled MathJax
when that skill is installed, so the numbers match posterly's own gates.
"""
import argparse
import pathlib
import re

from playwright.sync_api import sync_playwright

UNIT_PX = {"in": 96.0, "mm": 96.0 / 25.4, "cm": 960.0 / 25.4, "pt": 96.0 / 72.0, "px": 1.0}
MATHJAX = pathlib.Path(__file__).resolve().parents[2] / "posterly/assets/mathjax/tex-svg.js"

JS = """() => {
  const r = e => e.getBoundingClientRect(), q = s => document.querySelector(s), out = [];
  const foot = q('[data-measure-role="footer-strip"]') || q('[data-measure-role="footer"]');
  for (const k of ['header', 'banner']) { const e = q(`[data-measure-role="${k}"]`); if (e) out.push(`${k} height ${Math.round(r(e).height)} px`); }
  if (foot) out.push(`footer top ${Math.round(r(foot).top)} px`);
  document.querySelectorAll('[data-measure-role="column"], [data-measure-role="hero"]').forEach((c, i) => {
    const cards = [...c.querySelectorAll('[data-measure-role="card"]')];
    const bottom = cards.length ? r(cards.at(-1)).bottom : r(c).bottom;
    const gap = foot ? r(foot).top - bottom : NaN;
    out.push(`col${i} bottom ${Math.round(bottom)} px | gap to footer ${Math.round(gap)} px | card heights ${cards.map(x => Math.round(r(x).height)).join(', ')}`);
  });
  const p = q('[data-measure-role="poster"]');
  if (p) out.push(`poster box ${p.clientWidth} x ${p.clientHeight} px | content ${p.scrollWidth} x ${p.scrollHeight} px | overflow down ${p.scrollHeight - p.clientHeight} px`);
  return out.join('\\n');
}"""


def page_px(html_text):
    html_text = re.sub(r"/\*.*?\*/|<!--.*?-->", "", html_text, flags=re.S)
    m = re.search(r"@page\s*\{[^}]*size:\s*([\d.]+)(in|mm|cm|pt|px)\s+([\d.]+)(in|mm|cm|pt|px)", html_text)
    if not m:
        raise SystemExit("no '@page { size: W H }' rule found in the HTML")
    return round(float(m.group(1)) * UNIT_PX[m.group(2)]), round(float(m.group(3)) * UNIT_PX[m.group(4)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--settle-ms", type=int, default=2500, help="wait for fonts and math (default 2500)")
    a = ap.parse_args()
    src = pathlib.Path(a.html).resolve()
    w, h = page_px(src.read_text())
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h})
        if MATHJAX.exists():
            pg.route("**/mathjax@3/es5/tex-svg.js", lambda r: r.fulfill(path=str(MATHJAX), content_type="application/javascript"))
        pg.emulate_media(media="print")
        pg.goto(src.as_uri())
        pg.wait_for_timeout(a.settle_ms)
        print(f"viewport {w} x {h} px (print emulation)")
        print(pg.evaluate(JS))
        b.close()
    print("\nposterly's target: every column gap to the footer inside 30 to 50 px, and column bottoms within 5 px of each other.")


if __name__ == "__main__":
    main()
