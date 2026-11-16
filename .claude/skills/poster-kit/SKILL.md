---
name: poster-kit
description: Run the whole conference-poster job from one command. Asks the few questions it cannot answer from the files, measures past award posters to set targets, builds the poster with the posterly skill, reviews it against those targets and against the paper, then builds the extras (side sheets and talking points with a route map). Use when the user types /poster-kit, or asks to make a research poster "end to end" with its handouts.
disable-model-invocation: true
---

# poster-kit

One command, five stages. The poster itself is built by the `posterly` skill. poster-kit does what posterly does not: it collects the inputs once, sets targets from real award posters, checks the result against those targets and against the paper, and builds the sheets that go beside the poster.

Never edit files inside `~/.claude/skills/posterly`. That folder is a copy of someone else's project, and an update would overwrite any change.

All scripts are in `scripts/` and run with `uv run <script>`. Each one prints its own usage with `--help`.

## How to run

1. **Check the setup** (stage 0).
2. **Ask** the open questions in one round (stage 1).
3. Then **run stages 2 to 5 without stopping**. The only planned stop is the design choice inside stage 3, because that choice belongs to the user.

Tell the user in one line when each stage starts and ends. Keep going through ordinary errors. Stop only for a real blocker or a decision that is the user's.

Write every answer, target, and decision into `poster/POSTER_INPUTS.md` as you go. A later session, or a later stage after the context is summarized, reads that file and does not ask again.

## Running one part alone

The user may ask for one piece only: "is my poster too crowded?", "make talking points", "make a sheet with all results". Then do only that stage. Read its reference file and use its scripts. The paths in this file (`poster/`, `_final/`) are the defaults for a full run. For a single piece, write where the user says, and record your choices in a short notes file next to the output.

## Stage 0: setup check

Run these and fix what is missing before asking anything:

- `ls ~/.claude/skills/posterly/SKILL.md` . If it is missing, tell the user to install posterly and stop.
- `uv --version`, `pdfinfo -v` (poppler). On macOS: `brew install poppler`.
- If `poster/POSTER_INPUTS.md` already exists, read it. Skip every question it answers.

## Stage 1: questions, then the inputs file

Read `references/inputs.md`. It lists what to find in the project first and what to ask.

Look before you ask. Authors, title, and figures are in the paper source. The poster size is on the venue's poster-instructions page: fetch it and quote the rule. Ask only what the files and the web cannot answer, in one `AskUserQuestion` round of at most four questions, with a recommended option first.

Then copy `assets/templates/POSTER_INPUTS.md` to `poster/POSTER_INPUTS.md` and fill it.

## Stage 2: benchmark against award posters

Read `references/benchmark.md`.

```bash
uv run scripts/fetch_award_posters.py --venue neurips --years 2023 2024 2025 --out poster/reference_award_posters
uv run scripts/measure_poster.py --refs poster/reference_award_posters --out poster/work/ref_measures.json
```

Then look at the images yourself. Numbers show how much; only looking shows how the story is told. Write the targets and the shared pattern into the "Benchmark" part of the inputs file.

## Stage 3: build the poster with posterly

Read `~/.claude/skills/posterly/SKILL.md` and follow it from its first step, with `poster/POSTER_INPUTS.md` as the source of answers. The user started this pipeline, so running posterly's workflow here is what they asked for.

- posterly asks for a design choice between 2 or 3 rendered candidates. Show them and wait. This is the one planned stop.
- Read `references/content.md` before writing poster text, and `references/plots.md` before making any plot. Invoke the `dataviz` skill before the first plot.
- When posterly's `measure` stops with "content extends past the canvas", run `scripts/probe_layout.py poster/poster.html` to see which column is too tall.

## Stage 4: review loop

Repeat until all four pass, at most three rounds. Read `references/content.md` for how to cut.

1. **Facts.** Start a fresh subagent that did not write the poster. Give it the poster text and the paper source. It labels every number and claim `supported`, `contradicted`, or `unverifiable`. Fix everything that is not `supported`. Run this again after every rewrite, because rewrites add new claims.
2. **Measure.** `pdftoppm -r 150 -singlefile -png poster/poster.pdf poster/poster`, then `uv run scripts/measure_poster.py --mine poster/poster.png --refs poster/reference_award_posters --out poster/work/measures.json`. Every row should read "inside the range".
3. **Look.** View the poster next to two reference posters. Ask: is there one finding a passer-by gets in five seconds?
4. **Print file.** `uv run scripts/check_pdf.py poster/poster.pdf --size <W>x<H>mm` must pass, with 0 raster images. Posterly's own gates must pass too.

If the user disagrees with a cut, keep both versions and let them compare. The poster is theirs.

## Stage 5: extras

Read `references/extras.md`. Talking points are always built. Side sheets are not a fixed list: decide which ones this paper needs from what the poster left out and what visitors will ask, as that file describes. Tell the user your list in one line each, then build it. Build any sheet the user asked for by name.

| Extra | Start from | Build |
|---|---|---|
| Side sheets, chosen from this paper's own open questions | `build_sheet.py init side_sheet` | `build_sheet.py pdf` |
| Talking points with route map | `assets/templates/talking_points.md` | `route_map.py`, then `build_talk.py` |

Every sheet gets the same fact check as the poster. Every sheet PDF must pass `check_pdf.py`.

## Hand-over

Put the results in two folders, and say what is in each:

- `_final/print/`: the poster PDF and every sheet that goes on the wall.
- `_final/presenter/`: talking points (PDF and markdown), the route map, and a PNG of the poster.

End with a short report: what was built, what was checked and how, and a pinned list of anything the user must still confirm (a link you could not open, a number computed for a sheet that is not printed in the paper, the print deadline).

## Reference files

| File | Read it when |
|---|---|
| `references/inputs.md` | Stage 1, before asking anything |
| `references/benchmark.md` | Stage 2, and when reading the measure table in stage 4 |
| `references/content.md` | Before writing or cutting poster text; the fact-check prompt is here |
| `references/plots.md` | Before making any plot for the poster or a sheet |
| `references/extras.md` | Stage 5 |
| `references/pitfalls.md` | When something breaks, and once before stage 3 |
