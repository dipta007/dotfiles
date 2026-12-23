---
name: docs
description: Use when the user wants an editable document, report, proposal, resume, cover letter, contract, policy, form, template, worksheet, essay, handbook, guide, cheat sheet or SOP to keep, share, submit, print or sign.
---

# Documents in Kiro

Keep a plan, comparison, summary or notes requested in chat in the reply. When the user wants a file, honor the requested format and destination. Default to an editable local `.docx` for prose.

| Request | Kiro skill or action |
|---|---|
| Document, Word file, template, comments or tracked changes | Load `docx`. |
| Presentation or spreadsheet | Load `pptx` or `xlsx` for an editable local file. |
| PDF, including an export for print | Load `pdf`. Keep the original editable source. |
| Markdown or plain text | Use the file write tool for the requested local file. |
| Explicit live Google Drive, Docs, Sheets or Slides task | Load `google-workspace` before accessing the file. |

1. Read the supplied material and any template. Identify the reader, purpose, length, required sections and sources. For a link you cannot access, request a local export or pasted text. Never imply that you read it.
2. Outline new documents with headings. Fill each section from verified material. Keep existing styles, comments and revisions when editing. Preserve the original unless the user requests an in-place edit. Never silently turn a request for suggestions into direct edits.
3. Reopen the output. Check content, links, section order, page limits and layout using the format skill. Return the actual local path and disclose any checks you could not run.

“A proposal to send to my team” calls for an editable local file. Sending it, uploading it or changing access requires a separate explicit request.
