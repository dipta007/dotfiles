---
name: fact-check
description: "Verify a generated document against actual code and git history"
disable-model-invocation: true
---

Load the `visual-explainer` skill and fact-check the document named by `$ARGUMENTS`. If no argument is given, use the most recently modified HTML file in `~/.agent/diagrams/`.

## Claim extraction

Read the target document. Extract verifiable claims about file paths, function/type/module names, behavior, architecture, data flow, APIs, commands, dependencies, tests, performance, defensive security, and Git history. Skip subjective design opinions.

## Verification

For each claim, inspect the actual source or Git history. Re-read referenced files. For diff reviews, compare before and after with `git show` or the relevant range. For plan docs, verify referenced files, functions, and types exist and behave as described.

Classify claims as verified, corrected, unsupported, or unverifiable. Preserve the document's structure. Correct factual errors in the target document in place and add a verification summary that lists what you checked and changed.

For HTML, match the existing page style and open the result in the browser. On macOS, use the shell tool with `open` and the resolved local path if no browser tool can open the file. For Markdown, or if you cannot open the HTML, report the path in chat.
