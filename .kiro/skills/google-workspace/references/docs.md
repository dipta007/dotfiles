# Google Docs

## Structure and editing

Read the outline, target tab and surrounding paragraphs. Check comments, links, suggestions, headers and footnotes that the change could affect. A repeated phrase may occur in several tabs. Find it, confirm the surrounding text and change only the requested occurrence. Recheck after each edit. Never replace the whole document to fix one passage.

If asked to suggest, verify **Suggesting** before typing and confirm the result appears as a suggestion. For comments, verify the anchor and whether posting will notify someone. Avoid mentions or assignments without explicit consent. Leave existing discussions and suggested edits intact. If a mode is unavailable, stop and offer proposed wording separately.

## Design

- Plan sections around the reader's questions. Lead a summary with the answer. Match supplied wording, quotes, numbers, source limits and length.
- Use the document's paragraph and heading styles. Keep heading levels in order. Use native lists and automatic numbering. Check where numbering restarts.
- Match neighboring tables, label columns, align numbers and check wrapping. Keep headings with the next paragraph. Preserve existing page size, margins, breaks and pageless mode.
- For a new document, set body and heading styles once. Use one clear type hierarchy and reserve emphasis for key phrases.

## Verify

Check the outline, changed text, links, list order, table boundaries and original comments after saving. Use page view or an authorized PDF export to check page limits, clipped content and blank pages. State any checks you could not perform.

For a supplied Docs API JSON file, `uv run --no-project scripts/docs_index.py outline DOC.json` lists tabs and suggestions. `find DOC.json "phrase"` reports UTF-16 positions within paragraphs. These positions go stale after edits. `new-table` and `fill-table` print local request drafts. Preserve the tab and revision IDs with the draft. Never use these offsets as browser selection coordinates.
