---
name: generate-slides
description: "Generate a slide deck as a self-contained HTML page"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate a slide deck for: $ARGUMENTS

Before writing HTML, read `templates/slide-deck.html` and `references/slide-patterns.md` from the loaded skill's base directory. Read only the shared CSS and library sections needed for the source.

Plan the deck first: inventory the source, map every item to slides, choose a narrative arc, and assign a composition to each slide. Use the 10 slide types and navigation from the slide patterns and template, including carousel dots, previous/next controls, slide count, and keyboard controls. Keep each slide to `100dvh`. Split dense content across slides rather than scrolling or dropping content.

Use diagrams, charts, tables, SVG accents, and images only when they clarify the story. Use source images when available. If the user also asks for new images, use an available image-generation tool and embed the result. Vary the compositions and avoid three centered slides in a row.

Write to `~/.agent/diagrams/` and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
