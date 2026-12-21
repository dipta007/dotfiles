# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Check a print PDF: page count, page size, raster images, embedded fonts.

Usage:
  uv run check_pdf.py poster.pdf --size 1400x900mm
  uv run check_pdf.py sheet.pdf --size letter --pages 1
  uv run check_pdf.py talk.pdf --size letter --pages any --allow-raster

Needs the poppler tools pdfinfo, pdfimages, and pdffonts on PATH.
Exit code 0 means every check passed.
"""
import argparse
import re
import shutil
import subprocess
import sys

PT_PER_MM = 72 / 25.4
NAMED = {"letter": (215.9, 279.4), "a4": (210.0, 297.0), "a3": (297.0, 420.0), "a0": (841.0, 1189.0)}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def parse_size(text):
    """Return (width_mm, height_mm). Accepts letter, a4, 1400x900mm, 140x90cm, 55x35in."""
    key = text.strip().lower()
    if key in NAMED:
        return NAMED[key]
    m = re.fullmatch(r"([\d.]+)\s*x\s*([\d.]+)\s*(mm|cm|in)", key)
    if not m:
        raise SystemExit(f"cannot read size '{text}'. Use letter, a4, 1400x900mm, 140x90cm, or 55x35in.")
    w, h, unit = float(m.group(1)), float(m.group(2)), m.group(3)
    k = {"mm": 1.0, "cm": 10.0, "in": 25.4}[unit]
    return w * k, h * k


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--size", help="expected page size, for example letter, a4, or 1400x900mm")
    ap.add_argument("--pages", default="1", help="expected page count, or 'any' (default 1)")
    ap.add_argument("--allow-raster", action="store_true", help="do not fail when the PDF holds raster images")
    ap.add_argument("--tol-mm", type=float, default=1.0)
    a = ap.parse_args()

    for tool in ("pdfinfo", "pdfimages", "pdffonts"):
        if not shutil.which(tool):
            raise SystemExit(f"{tool} not found. Install poppler (macOS: brew install poppler).")

    ok = True
    info = run(["pdfinfo", a.pdf])
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    w_pt, h_pt = map(float, re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", info).groups())
    w_mm, h_mm = w_pt / PT_PER_MM, h_pt / PT_PER_MM

    if a.pages != "any":
        good = pages == int(a.pages)
        ok &= good
        print(f"[{'PASS' if good else 'FAIL'}] pages = {pages} (expected {a.pages})")
    else:
        print(f"[INFO] pages = {pages}")

    if a.size:
        ew, eh = parse_size(a.size)
        good = abs(w_mm - ew) <= a.tol_mm and abs(h_mm - eh) <= a.tol_mm
        ok &= good
        print(f"[{'PASS' if good else 'FAIL'}] page size = {w_mm:.1f} x {h_mm:.1f} mm (expected {ew:.1f} x {eh:.1f} mm)")
    else:
        print(f"[INFO] page size = {w_mm:.1f} x {h_mm:.1f} mm")

    rows = [l for l in run(["pdfimages", "-list", a.pdf]).splitlines()[2:] if l.strip()]
    good = not rows or a.allow_raster
    ok &= good
    tag = "PASS" if not rows else ("INFO" if a.allow_raster else "FAIL")
    print(f"[{tag}] raster images = {len(rows)}" + ("" if not rows else "  (a raster plot or logo pixelates in large print; export it as vector)"))

    fonts = [l for l in run(["pdffonts", a.pdf]).splitlines()[2:] if l.strip()]
    not_embedded = [l.split()[0] for l in fonts if re.search(r"\bno\b\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$", l)]
    good = not not_embedded
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] fonts = {len(fonts)}, not embedded = {len(not_embedded)} {not_embedded if not_embedded else ''}".rstrip())

    print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
