# Extras: what goes beside the poster

The poster is cut down to one story. The extras hold what was cut, and help the presenter. Two to four sheets beside a poster work. More than that looks cluttered and nobody reads them.

All sheets share `assets/sheet.css`, so they look like one set. Set its three color tokens (`--head`, `--a`, `--b`) to the poster's own colors in a `<style>` block in each sheet. Take the colors from the poster's `design_tokens.json` or its CSS. When only an image exists, sample the pixels of the header band and of the two series colors.

The classes `.a` and `.b` color a word in a series color. Use them only to name the two series in running text, and only when the poster does the same. All other text stays in the ink color.

## Talking points are always built

Every presenter needs a script and the likely questions. See "Talking points" below.

## Side sheets: decide them from this paper

There is no fixed list of side sheets. Which ones to make depends on what this paper is, what was cut from this poster, and what this audience will ask. Decide after the poster is final, because only then do you know what it leaves out.

**How to decide**

1. **List what the poster left out.** Go through the paper section by section and note every result, setting, definition, and detail that is not on the poster. The cut list from stage 4 is the start.
2. **Write the questions a visitor will ask.** Think as three people: an expert in the same area, a researcher from a nearby area, and a reviewer who doubts the main claim. Write the 8 to 10 questions they would ask at the poster. Use the paper's own limitations, appendix, and rebuttal or review text if the project has it. Those are the questions real readers already asked.
3. **Mark each question.** Can the presenter answer it by pointing at the poster? Then it needs nothing. Can they answer it in one spoken sentence? Then it goes into the "Likely questions" of the talking points. Does the answer need to be seen (a table, a plot, an exact text, a diagram, examples)? Then it is a side-sheet candidate.
4. **Keep the candidates that pass all three tests:**
   - Many visitors will ask it, or one kind of visitor always will.
   - The answer is in the paper or its files. A side sheet never shows new, unreviewed results.
   - It supports the poster's main story. A side result that starts a different conversation stays in the paper.
5. **Pick at most three**, ranked by how often the question will come. One sheet answers one question.

Write the chosen sheets, each with its question and its source in the paper, into `POSTER_INPUTS.md`. Tell the user the list in one line each before building. They may add or drop one.

**Examples, to show the kind of thinking. Do not treat them as a menu.**

| The paper | A visitor asks | A sheet that answers it |
|---|---|---|
| Evaluates many models, poster shows a few | "Where is my model?" | The full results for every model |
| Tests several settings, poster shows one | "What happens at another budget, size, or threshold?" | The same result across all settings |
| Depends on an instruction given to a model | "What exactly did you ask it?" | The exact prompt, with the changing parts marked |
| Proposes a method with several parts | "Which part gives the gain?" | The ablation table, redrawn for reading at a distance |
| Proves a theorem | "What do you assume, and where does the proof turn?" | The assumptions and a proof sketch in five steps |
| Releases a dataset | "What does one item look like? How was it collected?" | Six real examples and the collection pipeline |
| Reports a system or a training recipe | "What did it cost to run?" | Hardware, time, and cost per setting |
| Shows strong average results | "When does it fail?" | Typical failure cases, with one line on each |

A paper may need a sheet that is nothing like these. That is expected. Follow the questions, not the table.

Zero side sheets is a valid answer, when the poster and the talking points already cover the questions.

## Building a side sheet

```bash
uv run scripts/build_sheet.py init side_sheet poster/handout/<name>.html
# fill every TODO
uv run scripts/build_sheet.py pdf poster/handout/<name>.html _final/print/<Paper>_<name>_Letter.pdf
uv run scripts/check_pdf.py _final/print/<Paper>_<name>_Letter.pdf --size letter
```

- **Make the sheet look like a piece of the poster.** Copy the poster's header style, not only its colors. The template's header has `class="band"`: a dark band to the page edge with white text and the QR code on a white tile, which matches a poster with a dark header. Remove the class when the poster's header is light. Reuse the poster's other signature elements where they fit: a numbered section heading, a "finding" strip, stat tiles. Keep colored series words out of the dark band; they are not readable there.
- **The title is the question the sheet answers**, as a visitor would ask it.
- **The template is a starting layout, not a required one.** It has a plot, a small table, and takeaways. Change it to fit the answer: a grid of examples, a diagram, numbered steps, or one large table. Keep the header, the source note, and the footer.
- Whatever the layout, end with a note that says where every number or text comes from.
- Redraw the plot for the sheet's shape. Do not shrink a poster plot or a paper figure. See `plots.md`.
- When a sheet shows many rows, shade the rows of one group with a very light tint so the eye can separate them. Deep tints fight the data.
- When a sheet shows exact text (a prompt, pseudo-code, a config), copy it from the project file with code, never by retyping. Highlight the parts that change between runs and explain each in one line.
- The build fails when the content is taller than one page, when a TODO is left, or when an image is missing. Cut text; do not let it run to a second page. On success it prints the free space left on the page.
- The two-column block under the plot has a narrow left column. Widen it for a table with more columns: `:root { --two-left: 74mm; }`.

### Page size

US Letter is the default. For A4, add this to the sheet's `<head>`, after the stylesheet link:

```html
<style>@page { size: 210mm 297mm; margin: 0; } :root { --page-w: 210mm; --page-h: 297mm; }</style>
```

Then lay the plot out for that shape. Letter is wider and shorter than A4, so row spacing and panel widths change.

## Talking points

The presenter has about two minutes per visitor. The talk is a walk across the poster: point at a spot, say two or three sentences, move on.

1. Copy `assets/templates/talking_points.md` and write the script. Use the `writing-craft` skill.
2. Make the route map:
   ```bash
   uv run scripts/route_map.py poster/poster.png --grid poster/work/grid.png   # view it to read coordinates
   uv run scripts/route_map.py poster/poster.png --stops poster/work/stops.json --out _final/presenter/<Paper>_talk_route.png
   ```
   View the route map. Each marker should sit on the thing the script says to point at, without covering its number.
   - For a small target (one bar, one number), zoom the grid with `--region x0,y0,x1,y1` to read its position. Then put the marker beside the target and add `"to": {"x": .., "y": ..}` so a thin leader points at the exact spot. `"r": 0.7` makes one marker smaller.
   - Add `--no-line` when the line between stops would run across a figure.
3. Build the PDF. Set `--wpm` to the user's pace and `--target-seconds` to the length they asked for. Pass the poster and the stops file too, so every stop gets a close-up:
   ```bash
   uv run scripts/build_talk.py _final/presenter/<Paper>_talking_points.md --route _final/presenter/<Paper>_talk_route.png \
       --poster poster/poster.png --stops poster/work/stops.json \
       --out _final/presenter/<Paper>_talking_points.pdf --wpm <pace> --target-seconds <length>
   uv run scripts/check_pdf.py _final/presenter/<Paper>_talking_points.pdf --size letter --pages any --allow-raster
   ```
   The talking points may run over several pages, and the route map is a raster image by nature. That is why the check needs those two flags.
   - **Close-ups.** With `--poster` and `--stops`, each stop shows a small crop of the poster with a ring on the exact spot. The map on page 1 gives the path; the close-up gives the spot, next to the words. View the PDF and check every ring. The ring is drawn at the stop's `to` point when it has one, otherwise at its `x` and `y`. So when a map marker sits beside its target, give that stop a `to` point on the target itself: the map then draws a pointer, and the close-up rings the target. When a target is wide (a whole chart, a row of tiles), add `"zoom": 0.4` to that stop in `stops.json` so the crop shows all of it.

| The user speaks | `--wpm` |
|---|---|
| calmly, or to a mixed audience | 130 |
| at a normal pace | 150 |
| fast | 170 |

Plan about three to four stops per minute: 4 or 5 stops for one minute, 7 for two minutes, 9 for two and a half.

Writing the script:

- **Write for the stated listener.** For a newcomer, open with a picture from daily life, then map it onto the paper's terms.
- **Every stop names an exact spot** ("the long orange bar marked with the main number"), not a section ("the results").
- **Say what a number means** right after saying it.
- **The path follows the poster's reading order**, with at most one jump. Seven to nine stops fit in two and a half minutes.
- **Use a marker color the poster does not use**, and say on the page that the markers are talk stops, not the poster's section numbers.
- **Check the time by counting.** `build_talk.py` counts the spoken words, warns when a stop's written time does not match its words, and counts the short version too. Ask the user how fast they speak. A fast speaker needs more words to fill the same time, not fewer.
- **Read plot labels from the poster image.** Numbers inside figures are not in `poster.html`; they live in the linked SVG files. Read them from the PNG, then confirm each one in the paper's tables.
- **Fact-check the script like the poster.** Use the prompt in `content.md`, and add two checks for a spoken script: every "Point at" label names something that is really at that spot, and every simplified phrase still says what the paper says ("the tokens it used the first time" is not "the tokens it needs").
- **Record your choices** (pace, stops left out, why) under "Notes for editing" in the markdown. That section is not printed.
- **"If you only have 20 seconds"** points at one stop and gives three sentences: the question, the finding, why it matters.
- **Likely questions** are the hardest ones you can think of, each with a place to point (the poster or a side sheet) and a two-sentence answer with one number from the paper. Add the questions that each side sheet answers.
- The talking points are for the presenter. Put them in `_final/presenter/`, not with the wall sheets, unless the user says otherwise.
