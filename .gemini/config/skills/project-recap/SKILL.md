---
name: project-recap
description: "Generate a visual project recap for context switching"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate a self-contained HTML project recap.

## Data gathering before HTML

Read the project identity files (`README`, changelog, package and build files), top-level tree, and key entry points and source files. Inspect current Git status, recent commits, and unmerged or stale branches using read-only commands. Search for TODO and FIXME in recent files. Read progress or todo notes if present. Focus on what a returning developer needs to understand the project again.

## Verify before generating

Cite command output or file:line evidence for project state, module/function/type names, recent activity, current blockers, and next steps. Do not invent progress or rationale.

## Required page sections

1. Project identity: purpose, stack, and entry points.
2. Architecture snapshot: Mermaid or hybrid diagram of current modules.
3. Recent activity: group related changes and explain them together.
4. Current state: uncommitted work, branches, TODOs, known blockers.
5. Mental model map: key modules, data flow, and command, test, and deployment paths.
6. Risks and technical debt: areas that need extra care.
7. Useful commands and files.
8. Likely next steps, based only on evidence.

Use responsive navigation and compact reference tables for file maps and commands. Follow the skill's Mermaid, overflow, and delivery rules.

Write to `~/.agent/diagrams/` and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
