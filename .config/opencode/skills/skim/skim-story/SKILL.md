---
name: skim-story
description: Use when the user wants a plain-language story or an analogy-driven explanation of an arXiv paper.
---

1. Get the arXiv ID from the user's request. Accept a bare ID or an `arxiv.org` abstract, HTML, or PDF URL. Remove any `.pdf` extension and keep the version suffix, if present.
2. Read [the summary prompt](references/story.md) from this skill's base directory.
3. Read the full paper. If available, discover the arXiv paper download tool and pass it the ID. Follow its pagination or read individual sections when the response is truncated. Otherwise, fetch `https://arxiv.org/html/<id>` and use an available PDF reader on `https://arxiv.org/pdf/<id>` if HTML is missing or incomplete. Check tables or figures in the PDF when the extracted text omits them. If the full text is unavailable, say so and ask for the paper instead of summarizing from the abstract alone.
4. Follow the summary prompt. Return only the summary in Markdown.
