---
description: List the phd-skills commands available in OpenCode and their inputs.
---

# PHD-Skills Help

Display a short overview of the OpenCode command port. On invocation, read the command files under `~/.config/opencode/commands/phd-skills/` if accessible to verify the list. Report an unavailable file or directory as unverified.

| Command | Use |
|---------|-----|
| `/phd-skills/xray` | Audit a supplied paper against supplied evidence in five dimensions. |
| `/phd-skills/factcheck` | Check supplied BibTeX entries and cited claims. |
| `/phd-skills/gaps` | Give a research topic to map its literature and validate possible gaps. |
| `/phd-skills/fortify` | Supply a manuscript and results to rank ablations and prepare for reviewers. The venue is optional. |
| `/phd-skills/help` | Show this overview. |

Mention that the Claude-specific setup command, hooks, and bundled skills and agents are outside this command port. Do not report them as active in OpenCode. Tell the user they can supply paper material as composer attachments, pasted excerpts, or explicitly named files. If they ask for related OpenCode skills or agents, list only entries visible in the current session.
