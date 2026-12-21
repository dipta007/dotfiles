---
name: revise-claude-md
description: "Update project instructions with lessons from the current session"
disable-model-invocation: true
---

Review this session for reusable lessons about working in the repository. User input: $ARGUMENTS

1. Look for useful commands, coding patterns, testing approaches, environment details, and recurring pitfalls. Skip obvious advice, one-time fixes, and information already in the instructions.
2. Use `glob` and `read` to find the relevant project instruction files. Prefer `AGENTS.md`; `CLAUDE.md` is the same-directory fallback if `AGENTS.md` is absent. Respect the scope of nested files. Propose shared guidance in the relevant team instruction file. For personal guidance, use an existing local instruction file only if it is loaded by OpenCode and ignored by Git. If there is no such file, show the proposal in chat and ask where it should go. Do not put personal notes into shared instructions.
3. Draft one concise line per lesson. Use the format `command or pattern: brief explanation`.
4. Show the target path, one line explaining why the change helps, and the exact proposed diff for each file.
5. Ask whether to apply the changes. Use the edit tool only for approved files and changes.
