---
name: diff-review
description: "Generate a visual diff review for code changes"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate a self-contained HTML diff review.

## Scope detection

Interpret `$ARGUMENTS` as a branch, commit, range, PR, or `HEAD`. If no argument is given, compare the working tree against `main` or `master`. For a PR, use read-only `gh` queries if available, or inspect the corresponding local refs.

## Data gathering before HTML

Use read-only Git commands to gather diff stats, name-status, changed files, line counts, public API/type/function changes, added/removed files, docs/changelog changes, tests touched, and dependencies/config changes. Read changed files in full plus surrounding code paths needed to validate behavior. If reviewing committed work, read commit messages. If this session created the work, use available progress or plan notes for rationale.

## Source verification

Before generating, know and cite:

- Exact changed files and line-count scope.
- Each function, type, and module name referenced.
- Before/after behavior for important changes.
- Likely coupling and test impact.

Use file paths, command outputs, or file:line evidence. Do not invent rationale or code paths.

## Required page sections

1. Executive summary: intuition, problem solved, factual scope.
2. File map: full tree, color-coded new/modified/deleted; compact, with `<details>` if long.
3. Architecture impact: Mermaid or hybrid diagram when relationships matter.
4. Before/after behavior: side-by-side visual comparison.
5. Risk review: correctness, tests, API compatibility, defensive security and privacy, performance, maintainability.
6. Coupling map: dependencies, hidden coupling, migration/release concerns.
7. Review recommendation: merge readiness, blockers, follow-ups.

Use diff color language consistently: red for removed/before, green for added/after, amber for modified/risk, and blue for neutral context. Use responsive section navigation for four or more sections. Follow the skill's Mermaid and overflow rules.

Write to `~/.agent/diagrams/` and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
