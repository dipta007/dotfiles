# Plots for large print

A paper figure is made for a page held at reading distance. On a poster it is read from two metres and printed a metre wide. Reusing the paper figure usually fails twice: the labels are too small, and it shows more series than a passer-by can take in. Redraw it for the poster when the user allows new plots.

Invoke the `dataviz` skill before the first plot. It decides the chart type and a validated color palette. This file covers only what large print adds.

## Vector, always

Print shops scale the PDF. A raster plot turns soft or blocky; a vector plot stays sharp at any size.

- Save as SVG. Place it in the HTML with `<img src="plot.svg">`. Chromium keeps it vector in the PDF.
- In matplotlib, set `svg.fonttype` to `path`. Text becomes outlines, so the plot looks the same on every machine and never falls back to another font.
- Check the result: `uv run scripts/check_pdf.py poster.pdf` must report 0 raster images. A logo or a photo is the usual cause when it does not. Use an SVG logo. A photo is the one acceptable raster image; pass `--allow-raster` and say so.

## Draw at the true printed size

Set the figure size to the size it will have on the poster, in millimetres (`figsize=(w_mm / 25.4, h_mm / 25.4)`). Then every font size and line width you set is the real printed size, and you can reason about it.

- Take the plot's text sizes from the poster's own type scale. Axis and tick labels should be no smaller than the poster's caption size. The called-out number should be near the body size.
- Lines and markers must be thick enough to survive distance. On the poster: lines around 0.6 to 0.9 mm, markers 3 mm or more.
- A side sheet is read at arm's length, so it uses smaller marks: text 7.5 to 9 pt, lines 0.3 to 0.5 mm, markers 2 to 2.5 mm. With many rows, check that neighbouring markers do not touch.
- A plot drawn at page size and scaled up has hair-thin lines and labels nobody can read. This is why you do not reuse the paper's figure file.

## Use the poster's fonts

Use the same typeface as the poster and the sheets, so plot text matches the page. The skill ships Source Sans 3 as `.ttf` in `assets/fonts/plot/` (regular 400 and semibold 600), ready for matplotlib.

Load each weight by its file path. Do not rely on `font.family` plus `fontweight`: the family names stored inside font files are often not what you expect (these two files even carry two different family names), and matplotlib then falls back to a default font without an error.

```python
from matplotlib import font_manager as fm
KIT = pathlib.Path.home() / ".config/opencode/skills/poster-kit/assets/fonts/plot"
REG = fm.FontProperties(fname=str(KIT / "source-sans-3-400.ttf"))
BOLD = fm.FontProperties(fname=str(KIT / "source-sans-3-600.ttf"))
ax.set_title("Panel name", fontproperties=BOLD, fontsize=10.5)
for lab in ax.get_xticklabels() + ax.get_yticklabels():
    lab.set_fontproperties(REG); lab.set_fontsize(8.6)
```

For another typeface, convert its `.woff2` to `.ttf` once:

```bash
uv run --with fonttools --with brotli python -c "from fontTools.ttLib import TTFont; f = TTFont('in.woff2'); f.flavor = None; f.save('out.ttf')"
```

## Fewer marks, direct labels

- Show the series that carry the story. Move the complete version to a side sheet.
- Put the name next to the mark where there is room. Keep a short legend for the rest.
- Call out the one number the heading claims, on the plot, near its mark.
- Use the real minus sign (U+2212) in labels and tick text. A hyphen looks short and thin at poster size.
- State the unit and what "higher" or "lower" means, in a few words under the axis.
- Bar charts start at zero.

## Data comes from the paper, through code

- Parse the numbers from the paper's own table files or result files in the script. Do not type them into the script by hand. A typed number is a number nobody can re-check.
- Assert the row and column counts you expect, so a changed table fails loudly.
- When you compute a new number (a mean over datasets, a gap, a count), compute it in the script and save it to a small JSON file next to the plot. In the sheet, write `<span data-k="key"></span>` where the number goes, and build with `build_sheet.py pdf ... --data summary.json`. The plot and the text then come from one source. State on the sheet that the number was computed and is not printed in the paper.
- Prefer a count ("above zero in 12 of 30") over a new average when the poster already prints an average of the same thing from different runs. Two averages that differ slightly look like a contradiction.
- Handle missing cells explicitly. Say in a note how many items each mean covers.

## Look at the output before placing it

Render the SVG to a PNG and view it. The validator and the gates do not see label collisions.

```bash
uv run --with pymupdf python -c "import fitz; p = fitz.open('plot.svg')[0]; z = 1400 / p.rect.width; p.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False).save('plot.png')"
```

- Larger fonts push labels into each other. Check every panel, not only the first.
- Check the smallest text at the size it will have on the page.
- When two values are equal and one mark hides the other, show that on purpose (a ring around the dot) and explain it in the note.
- When two values are close but not equal, one mark can still hide the other. Find these cases in code (distance smaller than the marker width) and nudge the two marks apart across the axis. Say in the note that this was done. A hidden mark is a missing data point to the reader.

## Keep one script per figure set

Keep the plot code in the project (`poster/work/plots/`), with one function per figure and one command that rebuilds all of them. The user will ask for changes after the first print proof.
