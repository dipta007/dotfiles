---
name: ml-metrics
description: "Turn an ML results file or W&B run into an interactive HTML metrics page"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate a self-contained HTML metrics table.

## Input detection

Interpret `$ARGUMENTS` as a metrics file (`.csv`, `.json`, `.jsonl`, or `.md`) or a W&B run ID or URL.

- File: read it directly.
- W&B reference, such as a W&B URL or `entity/project/run`: load `wandb-primary` and use the read-only W&B Public API to fetch the run summary metrics. If the source does not resolve, ask for a local file path. Do not invent a source.

## Data gathering before HTML

Parse one row per model or run and one column per metric. For accuracy, F1, precision, recall, AUC, BLEU, ROUGE, PSNR, and SSIM, higher is better. For loss, error, FID, LPIPS, WER, and perplexity, lower is better. If a metric name is unknown, mark its direction as unset and do not highlight a best value for it.

## Source verification

Use only values in the input. Never fabricate a number. If a cell is missing or cannot be parsed, leave it explicitly blank or use `n/a`. Keep the other rows and count skipped rows and cells.

## Required page sections

1. Title, source path, and row and column counts.
2. Sortable metrics table. For each metric with a known direction, highlight the best value and mark the direction with an up or down arrow.
3. One bar chart per numeric metric, with one bar per model. Use a zero baseline, colorblind-safe colors, direct value labels, and one clear message per chart.

Follow the skill's reference routing and final checklist. Write to `~/.agent/diagrams/` with a descriptive filename and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
