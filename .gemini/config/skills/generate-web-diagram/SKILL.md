---
name: generate-web-diagram
description: "Generate a standalone HTML diagram and open it in the browser"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate an HTML visual explainer for: $ARGUMENTS

Use the skill's reference routing and final checklist. Pick a representation that fits the topic: Mermaid for connected flows and topologies, CSS cards for text-heavy explanations, tables for matrices, or timelines for linear history.

Write to `~/.agent/diagrams/` with a descriptive filename and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
