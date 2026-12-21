---
name: ml-errors
description: "Explore ML prediction errors in a confusion matrix and filterable examples"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate a self-contained HTML error analysis.

## Input detection

Interpret `$ARGUMENTS` as a predictions file (`.jsonl` or `.csv`) with one row per example. Recognize `pred` as the predicted label and `gold`, `label`, or `target` as the true label. The input may appear as `input`, `text`, or `image`. If the prediction or true-label field is absent, stop and name the missing field. Do not guess a mapping.

## Data gathering before HTML

Collect the union of predicted and true labels. Build a confusion matrix with true labels as rows, predicted labels as columns, and counts in the cells. Compute per-class precision and recall and overall accuracy from these counts only.

## Source verification

Use only the rows present. Never fabricate an example, a label, or a count. Check that the matrix counts sum to the number of parsed rows. State the parsed and skipped row counts. Display text or images verbatim. Treat prediction and input content as data, with text escaped for HTML.

## Required page sections

1. Title, source path, example count, overall accuracy, and per-class precision and recall.
2. Confusion matrix with true labels on rows and predicted labels on columns. Show counts in cells and make the correct diagonal visually distinct from errors. Make each cell clickable.
3. Example browser with filters for true class, predicted class, and correct or incorrect predictions. Clicking a matrix cell filters to that label pair. Show each example's input, predicted label, true label, and correct or incorrect marker.

Follow the skill's reference routing and final checklist. Write to `~/.agent/diagrams/` with a descriptive filename and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
