---
description: Prepare and create one Git commit after approval
---

Prepare a single Git commit for the current changes. User input: $ARGUMENTS

Use the shell tool to check `git status --short`, `git diff HEAD`, `git branch --show-current`, and `git log --oneline -10`. Inspect untracked files separately before including them. If there is no `HEAD` yet, inspect the staged and unstaged diffs separately.

Show the exact files to stage and the proposed commit message. Ask for approval before staging or committing. After approval, recheck the approved changes, stage only those changes, and create one commit. If the changes differ or the index contains other changes, stop and ask how to handle them. Report the resulting commit.
