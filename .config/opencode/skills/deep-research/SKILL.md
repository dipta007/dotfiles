---
name: deep-research
description: Use when the user wants a substantial report that combines multiple sources, compares options, reviews studies, or analyzes a market, trend, industry or historical question.
---

# Deep research in OpenCode

Research and write directly. No delegation is required. Answer narrow factual questions directly. Respect requests for chat-only answers, local-only sources or a specific output format.

## Scope and organize

1. Identify the decision or question, audience, time period, location and constraints. Resolve ambiguities that would change the answer. State relevant assumptions.
2. Choose a short, specific title in the user's language. For a saved report, check existing `research_notes/` and `reports/` in the requested location or current workspace. Use a fresh title for both. Use only letters, numbers and spaces in generated path components. Never overwrite earlier work.
3. For an update, read relevant earlier notes, recheck claims that may have changed and answer the full question. For an independent redo, start fresh.
4. Split the question into distinct parts. For example, compare providers by price, capabilities, integrations and independent user evidence. Apply the same criteria and time window to each option.

## Gather and check

Read `references/researcher.md`. Run independent searches in parallel where allowed. Use `websearch` and `webfetch` or discover available tools in `execute` with `return search({namespace:'exa'})`. For literature, check `arxiv` and `semantic-scholar` the same way. For a requested personal library, check `zotero`. Use only returned tool paths and signatures. Respect rate limits. Never send private source text or identifiers to public search services.

Keep notes by topic in `research_notes/<title>/<topic>.md` when saving research. For chat-only work, keep notes in context. Check for missing perspectives, conflicting figures and weak sources. Make one focused follow-up pass for critical gaps. If access fails, use permitted alternatives and identify remaining limits. Never claim to have checked unavailable sources.

## Deliver

Read `references/report-writer.md`. Write a standalone report with inline citations. For a document, use `docs` and `docx` for an editable local `reports/<title>.docx` by default. Use `patch` for requested Markdown, or the matching local format skill for other requests. Keep publication and sharing separate.

Reopen the final file. Verify numbers, dates, conclusions and source links against the original evidence. Give the user the actual path, a short answer and important uncertainties.
