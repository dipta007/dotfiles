---
name: harness-engineering
description: Use when the user asks about harness engineering, agent-first development, structuring a repository for OpenCode, creating AGENTS.md or project docs, enforcing architectural boundaries, or preventing repeated coding mistakes with tests and CI.
---

# Harness engineering for OpenCode

Make the repository easy to understand and give agents fast feedback when they break a rule. Start with one real failure and the smallest check that would have caught it.

## Inspect first

Read applicable `AGENTS.md` files, existing project guidance, the module tree, manifests, tests and CI workflows. Trace one representative feature. Find the actual build, lint and test commands and any required environment. Separate verified commands from proposed ones. For an advice request, keep the plan in chat.

## Design the smallest useful change

| Observed problem | What to add or reuse |
|---|---|
| Agents miss project entry points | A short repository map in `AGENTS.md` |
| Code crosses a module boundary | An import rule or structural test |
| Design choices keep getting reversed | A short decision record under `docs/design/` |
| Style varies across modules | Existing formatter and examples in `docs/conventions.md` |
| Instructions go stale | A link check and ownership notes in `docs/quality.md` |

Preserve existing instructions and user work. Link to the actual documents. Create only the approved files. Record relevant decisions in the repository without private messages, credentials or chat transcripts.

Example entry point, adapted to the project's real paths:

```markdown
# Working in this repository

Read [Architecture](docs/architecture.md) before changing module boundaries.
Follow [Conventions](docs/conventions.md) for naming and tests.

## Boundaries
Services can call repositories. Repositories cannot import services.
Ask the owner before changing a public interface.

## Verification
Run the documented checks for the affected module and report any skipped checks.
```

Replace generic verification wording with tested commands. In `docs/architecture.md`, list each layer, its purpose and its allowed dependencies. Include one valid example and one violation. Use the project's existing linter or test framework where possible.

## Verify the feedback

1. Reproduce the failure in a disposable fixture. Check that the rule rejects the violation and names the offending modules. Verify a valid example passes.
2. Fix the cause, rerun the targeted check and run the relevant project suite. Check documentation links and command examples.
3. If CI changes are in scope, reuse the existing workflow and lockfile. Keep permissions minimal. Run quick checks before slower tests. Report what ran locally and what still needs CI.

Get explicit approval before adding dependencies, changing access, scheduling maintenance, committing, pushing or opening a pull request. Review repeated failures for missing guidance or test coverage.

Background: [Harness engineering](https://openai.com/index/harness-engineering/).
