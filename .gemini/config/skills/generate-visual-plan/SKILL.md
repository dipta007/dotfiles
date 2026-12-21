---
name: generate-visual-plan
description: "Generate a visual implementation plan"
disable-model-invocation: true
---

Load the `visual-explainer` skill and generate a self-contained HTML implementation plan for: $ARGUMENTS

## Research first

Read relevant repo files before planning. Identify entry points, existing patterns, affected modules, public APIs, tests, config/schema/data model, similar features, and constraints from README, CHANGELOG, and other docs.

## Required page sections

1. Goal and scope: what will change and what is outside the scope.
2. Current state: short diagram or table of the existing architecture.
3. Proposed design: architecture, data flow, and control flow, preferably Mermaid or hybrid cards.
4. Implementation sequence: ordered phases with dependencies.
5. File map: files to create, edit, or delete, and why.
6. Interfaces and contracts: types, APIs, schemas, CLI flags, config, events.
7. Risk and decision matrix: correctness, tests, migration, release, UX, defensive security and privacy, performance.
8. Test plan: unit, integration, end-to-end, and edge-case tests mapped to files.
9. Acceptance checklist: observable criteria for completion.

Give the overview and architecture the most space. Keep detailed file, test, and reference sections compact or collapsible. Follow the skill's Mermaid, table, overflow, and delivery rules.

Write to `~/.agent/diagrams/` and open the HTML in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. If you cannot open it, report the path.
