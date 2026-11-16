# Pitfalls

Each of these cost real time once. The fix is next to it.

## Process

| What goes wrong | Why | Do this |
|---|---|---|
| The poster ends up with far more sections and words than an award poster | Each addition looked reasonable on its own | Set targets in stage 2 before building, and measure against them in stage 4 |
| A sharpened sentence claims more than the paper | Rewrites happen after the fact check | Fact-check again after every rewrite |
| The same question is asked three times | Each stage looks for its own inputs | Write every answer into `POSTER_INPUTS.md` and read it first |
| Reference posters are gone in the next session | They were saved in a temporary folder | Save them inside the project |
| A measurement file loses the reference numbers | A later run wrote only one poster to the same file | Give each run its own file name |
| A finished file is overwritten by an experiment | The build wrote straight to the final name | Build a variant under a new name, compare, then replace |
| The fact-check subagent returns an overload error | A temporary service limit | Start it again. Do not skip the check. |

## Layout and CSS

| What goes wrong | Why | Do this |
|---|---|---|
| posterly's `measure` says "content extends past the canvas" and nothing else | It stops before per-card numbers | Run `scripts/probe_layout.py` |
| A sheet silently becomes two pages | The print engine moves overflow to a new page | Build with `build_sheet.py pdf`, which fails on overflow |
| A label wraps although it has `white-space: nowrap` | A broader rule sets `text-wrap: pretty` or `balance` on it | Take that element out of the broader rule |
| The page size is read wrong, or raw CSS appears as page text | A CSS comment contains `@page`, or a `</style>` tag | Keep HTML tags and at-rules out of CSS comments |
| Pale grey text is hard to read on paper | Office printers print light greys fainter than the screen shows | Print one proof page. Go one step darker if needed. |
| A new accent color looks like an existing one | It was picked without checking what is already used | List the colors on the page first, then pick one that is not among them |

## Plots

| What goes wrong | Why | Do this |
|---|---|---|
| Plot text is in a default font | The family name in the font file differs from the expected name | Print the family names after `addfont` and use the exact string |
| Labels collide after enlarging the type | Positions were tuned for the smaller size | Render and look at every panel after any size change |
| The PDF has raster images | A PNG logo, or a plot saved as PNG | Use SVG. Check with `check_pdf.py`. |
| A script patch fails on a string that is plainly there | The file holds a real minus sign or a non-breaking space | Edit with the Edit tool, or match on a shorter, plain part of the line |
| A number on a sheet is not in the paper | It was computed from the tables for the sheet | Compute it in code, save it, say so on the sheet, and flag it in the report |

## Shell and environment

| What goes wrong | Why | Do this |
|---|---|---|
| `rm -rf` outside the working folder is refused | A safety hook | Work inside the project or the scratchpad. Do not try to get around it. |
| `sed -z` fails | macOS `sed` has no `-z` | Use a short Python snippet for multi-line edits |
| A chained command writes files into the wrong folder | An earlier step failed, so `cd` never ran | Use absolute paths, and stop the chain on the first error |
| The one-page check differs between machines | Different browser versions lay text out slightly differently | The scripts pin the same Playwright version posterly uses. Keep them in step. |

## People

| What goes wrong | Why | Do this |
|---|---|---|
| The user wants a result back that was cut | The poster is theirs | Keep both versions and let them compare. Do not argue twice. |
| Nobody knows how many sheets fit beside the poster | The board size is not in the instructions | Say so, and ask the user to check before printing extra sheets |
