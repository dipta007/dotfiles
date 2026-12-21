---
name: clean-gone
description: "Review and clean up local branches whose upstream branches are gone"
disable-model-invocation: true
---

Find local Git branches marked `[gone]` and their associated worktrees. User input: $ARGUMENTS

1. Use the shell tool to list branches with `git branch -vv` and worktrees with `git worktree list --porcelain`. Match worktrees by branch name. If no upstream is marked `[gone]`, report that no cleanup is needed.
2. List the exact branches and worktree paths proposed for removal. Check candidate worktrees for uncommitted or untracked files. Exclude the current worktree, the main worktree, and any worktree with local changes. Report any branches with commits that would be lost and leave them out of automatic cleanup.
3. Ask for explicit approval of the list before removing anything. After approval, recheck the candidates. Remove an approved clean linked worktree before deleting its branch. Use `git worktree remove` without `--force` and `git branch -d`. If a command refuses, the state changes, or safe deletion cannot be confirmed, skip that item and report why.
4. Report which worktrees and branches were removed and which were skipped. Do not delete remote branches.
