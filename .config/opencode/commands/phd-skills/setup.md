---
description: Check the research environment and choose optional OpenCode setup steps
---

# Research setup

## Read-only checks

Start with the checks below, then report what is present, missing, or unavailable. Do not make changes during this step.

- Check the local timezone with `date +%Z` and, where available, `readlink /etc/localtime`.
- If the current repository has commits, inspect up to 50 recent commit subjects with `git --no-pager log -50 --format=%s`. Count subjects with internal jargon such as `wave-1`, `phase-internal`, or `internal-only`. Report counts without quoting private commit subjects.
- Count up to five recent training launches only from history or launch logs the user supplied. A fresh tool shell may have no interactive history. Do not open a private history file. Say when evidence is unavailable.
- Check for `README.md`, `AGENTS.md`, and the `CLAUDE.md` fallback at the project root. Explain which instruction file OpenCode will use.
- Report these as diagnostics only. They do not install hooks or register jobs.

Ask whether the user wants any of the following. Allow multiple choices and default to no changes.

1. **Notifications.** Explain built-in TUI alerts under `attention` in `~/.config/opencode/cli.json`. The shared-server plugin event stream can support a separate notifier, but it is not the Claude Stop hook and does not by itself monitor training jobs. For ntfy, Slack, or email, propose a private configuration without requesting credentials in chat. Do not store credentials or send a test notification unless the user explicitly confirms that separate action at use time. Feature selection does not count as confirmation.
2. **Research shell permissions.** Propose ordered `permissions` rules for action `shell` in the appropriate `opencode.json(c)`. Start with `ask` and keep any allowlist narrow, such as routine Git inspection. Explain the last matching rule wins and that CLI `session.permissions: autoaccept` can accept requests automatically. Do not broadly allow arbitrary Python, `uv run`, or TeX execution. Show the exact proposed rules and target file and ask before editing.
3. **Project instructions.** Propose a short `Research Integrity Rules` section for the applicable project `AGENTS.md`. If only a `CLAUDE.md` fallback exists, explain that creating a same-directory `AGENTS.md` takes precedence and propose preserving the active instructions. Show the exact diff, avoid duplicate rules, and ask before editing. Include these rules:
   - When paper text and code disagree, treat the implementation as the source of truth unless the user says otherwise.
   - Trace reported numbers to a specific file, log, or output. Flag numbers without evidence.
   - Verify technical claims about methods, losses, architectures, and training against the implementation.
   - Limit manuscript edits to what the user requested.
   - Verify author names, venue, and year against DBLP or an authoritative publication record. Mark unverified details.
4. **LaTeX.** Load the `latex-setup` skill if available. Start by checking the installed TeX and bibliography tools and reading the project's TeX requirements. List missing packages and propose a build check. Do not install anything without separate explicit confirmation that names the packages and install scope. Ask before running any build that writes files.

Use the shell tool only for fixed diagnostic commands. Never interpolate command arguments, filenames from output, credentials, or user-provided values into shell commands. If recurring monitoring comes up, describe available scheduling options and what they would check. Do not register, modify, or delete jobs.
