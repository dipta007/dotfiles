---
name: ml-samples
description: "Render a qualitative grid of images, text generations, or multimodal samples in HTML"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate an HTML sample grid.

## Input detection

Interpret `$ARGUMENTS` as one of these sources, with an optional `--inline` flag:

- A directory of images. If it has `input/`, `output/`, and `gt/` subfolders, match files by filename to show input, model output, and ground truth together. Otherwise, show each image as one cell.
- A JSONL file of text or multimodal samples. Recognize `prompt`, `output`, optional `reference`, and optional `image`, `input_image`, or `output_image` paths.

## Options

With `--inline`, embed images as base64 so the HTML is one portable file. By default, resolve each image path relative to its source, then link to it relative to the generated HTML file. State in the page that the links depend on the relative locations of the HTML and the images.

## Source verification

Render only what the data contains. Never invent a caption, a reference answer, or a missing file. If an expected paired file is missing, such as a `gt/` match, show the available files and note the gap. Display code and text verbatim, escaped for HTML.

## Required page sections

1. Title, source path, and sample count.
2. Responsive grid. For images, provide click-to-zoom and show each triple side by side with labels. For text, show prompt, output, and reference when present. If a reference exists, mark whether it equals the output by exact string comparison. Do not judge quality.

Follow the skill's reference routing and final checklist. Write to `~/.agent/diagrams/` with a descriptive filename and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
