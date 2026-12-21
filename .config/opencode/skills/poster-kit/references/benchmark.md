# Benchmark: set targets from real award posters

A poster drifts toward the paper: more sections, more words, smaller type. Looking at it does not catch the drift, because every single addition looks reasonable. Measuring it against posters that won awards does.

## Get the reference posters

```bash
uv run scripts/fetch_award_posters.py --venue neurips --years 2023 2024 2025 --out poster/reference_award_posters
```

- Works for NeurIPS, ICML, and ICLR. The script prints each paper's title and writes `manifest.json`. Read the titles and confirm that every saved file is an award paper. A wrong file in the set moves the range and can flip a verdict.
- Not every award paper uploaded a poster image. The script names each one it could not get. A year that gives zero posters is a warning sign, not normal: check the output.
- Aim for 6 to 10 posters over the last 2 or 3 years. Fewer than 5 gives an unstable range.
- For another venue, or when the download fails, collect images by hand into that folder. Good sources: the venue's virtual site, project pages of award papers, and the user's own favourites.
- Keep the folder inside the project, not in a temporary folder. A later session needs it again.

## Measure

```bash
uv run scripts/measure_poster.py --refs poster/reference_award_posters --out poster/work/ref_measures.json
```

| Number | What it means | How to use it |
|---|---|---|
| `words` | Every word the text reader finds, plot labels included | The main crowding signal. Target the median. Stay under the maximum. |
| `body_line_pct` | Height of a normal text line as a percent of the poster height | Readability from a distance. Stay at or above the median. |
| `text_area_pct` | Share of the poster covered by text boxes | High together with high `words` means a wall of text. |
| `blank_pct` | Share that is plain background | Low means no room to breathe. |

`text_area_pct` counts headline type and body type together. A poster with a large, well-made headline can score like a wall of text. Read it together with `words` and with what you see.

These numbers come from a text reader, so they are estimates. Compare numbers only when the same tool measured both sides. A word count from the poster's HTML is not comparable, because it misses the words inside plots.

Count the sections by eye while you look. Award posters usually have 4 to 6. Write the count into the targets.

## Look, then write down the pattern

Open the images. Numbers do not show how the story is told. Note, for the strongest two or three:

- Where the main finding sits, and how large it is printed.
- What the headings say. Strong posters use claims ("Method X halves the error on long inputs"), not topics ("Results").
- How much area is figures, and whether callouts sit on the plots.
- How many colors carry meaning.
- What the weaker ones do that you should avoid.

Pick the two or three references closest to this paper's type (method, benchmark, theory). They are the ones to imitate.

## Write the targets into the inputs file

Under "Benchmark" in `poster/POSTER_INPUTS.md`:

- Targets: sections, total words, body line percent. Give the median and the range.
- The shared pattern, as five or six short lines.
- What to avoid.

## Reading the comparison in stage 4

```bash
uv run scripts/measure_poster.py --mine poster/poster.png --refs poster/reference_award_posters --out poster/work/measures.json
```

- "inside the range" on every row is the pass condition. The verdict also says how many references your poster is higher than. The range uses only the lowest and highest reference, so one unusual poster can decide it. When your number passes only because of one outlier, say so and treat it as a warning.
- To find where to cut, add `--grid 4x3`. It prints the words in each cell of the poster and marks the dense cells. Match the dense cells to sections by looking at the poster.
- `words` above the range: cut content. Do not shrink the type to fit. See `content.md`.
- `body_line_pct` below the range: the type is too small. Cut content, then enlarge.
- Being near the top of the word range is acceptable for an evaluation or benchmark paper with many results. Say so in the report instead of hiding it.

Write each run to a new or clearly named file. Do not overwrite the reference measurements with a file that holds only your own poster.
