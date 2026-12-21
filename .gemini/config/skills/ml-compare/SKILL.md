---
name: ml-compare
description: "Compare two or more ML runs in an HTML report with metric deltas, a config diff, and optional training curves and sweep charts"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate a self-contained HTML run comparison.

## Input detection

Interpret `$ARGUMENTS` as two or more run sources, each a local path (`.json`, `.jsonl`, `.csv`) or a W&B run ID. The first run is the baseline unless the user names a different baseline. For W&B sources, load `wandb-primary` and use the read-only W&B Public API to fetch config, summary metrics, and history for the relevant metric keys. If W&B access is unavailable, ask for local exports instead.

## Data gathering before HTML

For each run collect a name, a flat `config` of hyperparameters, a `metrics` map, and optional `history` rows with a step and metric values. Align metrics across runs by key. Compute deltas against the baseline. For accuracy, F1, precision, recall, AUC, BLEU, ROUGE, PSNR, and SSIM, higher is better. For loss, error, FID, LPIPS, WER, and perplexity, lower is better. Use the direction to label a delta as a win, loss, or tie. If direction is unknown, show the delta without a verdict.

## Source verification

Use only values in the inputs. Never invent a metric, hyperparameter, or history point. If a run lacks a metric that another run has, show `n/a`. Note fields you skipped or omitted.

## Required page sections

1. Title and runs compared: names, source paths, and which run is the baseline.
2. Aligned metric table: one row per metric, one column per run, plus deltas against the baseline with win/loss/tie markers in the correct direction.
3. Config diff: show each run's value for only the hyperparameters that differ.
4. Training curves, if history exists: one line chart per history metric and one line per run, with step on the shared x-axis. Use honest axes, direct line labels, and colorblind-safe colors.
5. Sweep view, only if exactly one hyperparameter varies and the rest are shared: a small chart of a chosen metric against that hyperparameter.

Follow the skill's reference routing and final checklist. Write to `~/.agent/diagrams/` with a descriptive filename and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
