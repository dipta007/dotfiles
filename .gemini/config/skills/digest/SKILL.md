---
name: digest
description: "Generate one research-junshi digest using the existing research profile"
disable-model-invocation: true
---

Load `research-junshi` with OpenCode's `skill` tool. Run the Daily Digest Workflow once using `~/.local/share/opencode/research-junshi/profile.md` and `~/.local/share/opencode/research-junshi/config.md`. Keep both inputs private. Use the local date for `~/.local/share/opencode/research-junshi/digests/YYYY-MM-DD.md`. If today's digest already exists, ask before replacing it.

Use OpenCode research tools. This manual run does not schedule future runs. Only if the user explicitly requests automation, follow the skill's separate automation setup instructions.

Additional user instructions: $ARGUMENTS
