---
name: plan-review
description: "Compare an implementation plan against the current codebase"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate a self-contained HTML plan review.

## Inputs

Use `$ARGUMENTS` as the plan path or plan text. If neither is given, ask for the plan.

## Data gathering before HTML

Read the plan in full. Extract goals, assumptions, proposed files/functions/types, migrations, tests, rollout and release notes, and explicit risks. Read every referenced file and any affected importers and dependents. Use the search tool or `rg` to find existing patterns, similar implementations, public API boundaries, config/schema files, and tests.

## Source verification

For each proposed change, verify whether the referenced files, functions, and types exist. Check whether current behavior matches the plan, which effects on other components are missing, and whether proposed tests fit the current test style. Cite plan sections and file:line evidence.

## Required page sections

1. Plan summary: problem, core idea, scope.
2. Accuracy verdict: correct, stale, risky, unsupported, missing.
3. Current architecture: diagram of the affected subsystem only.
4. Proposed architecture: visual comparison against the current state.
5. Gap and risk matrix: correctness, tests, API, data model, UX, defensive security and privacy, performance, maintainability, release.
6. File-by-file review: proposed edits, current reality, recommendation.
7. Better plan: concrete corrections or simplifications.
8. Decision: approve, revise, or reject with rationale.

Distinguish the current and planned states visually. Include responsive navigation. Follow the skill's Mermaid, overflow, and evidence rules.

Write to `~/.agent/diagrams/` and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
