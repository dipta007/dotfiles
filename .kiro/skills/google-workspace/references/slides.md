# Google Slides

## Story and layout

Confirm the audience, purpose, slide count and time limit. Make the titles tell the story in order. Give each slide one message and only the evidence needed to understand it. A live talk can use notes for detail. A pre-read must stand on its own.

Inspect the filmstrip, theme, page dimensions and neighboring slides. Verify the exact slide and element before typing. Edit text in place to preserve layout, links, speaker notes, animations and comments. Use existing placeholders and native lists. Match the deck's grid, type, colors, margins and footer. Keep the body readable at presentation size. Shorten text or adjust the layout if it overflows.

Use only approved images and assets. Never make a private image public to insert it. For tables, label units and align numeric columns. For charts, read `references/charts.md` and `references/sheets.md`. Verify the source sheet and range. Creating, updating or exposing a linked source requires authorization. Check who can see the embedded data.

## Footnotes and sources

Place a short, readable source line under evidence. Include the publisher, date, relevant units and period. Link only material you actually checked. Identify estimates and explain assumptions in notes.

## Verify

Check slide order, notes and unchanged elements. Inspect affected slides in presentation view or an authorized export. Look for overlap, clipping, missing glyphs, stretched images, text wrapping and stale chart labels. Verify the saved deck before repeating any action.

With supplied Slides API JSON, `uv run --no-project scripts/slides_helper.py outline DECK.json` estimates geometry, overlaps and clipping. Dimensions use 914400 EMU per inch and depend on transform scale. Table dimensions depend on row heights and column widths. `build SPEC.json` prints a local draft from inch-based measurements. Its warnings cannot replace a visual review.
