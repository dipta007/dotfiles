---
name: commit-push-pr
description: "Prepare a commit, push, and pull request after approval"
disable-model-invocation: true
---

Prepare one commit and a pull request for the current changes. User input: $ARGUMENTS

Use the shell tool to inspect `git status --short`, `git diff HEAD`, and `git branch --show-current`. Inspect untracked files separately before including them. If there is no `HEAD` yet, inspect the staged and unstaged diffs separately. If `HEAD` is detached, ask which branch to use.

Show the exact files to stage, proposed commit message, branch, `origin` destination, and pull request title, body, and base. If the current branch is `main`, propose a new branch. Ask for explicit approval to make these changes, commit, push, and open the pull request.

After approval, recheck the branch and approved changes. Create the branch if needed, stage only the approved changes, make one commit, push to `origin`, and create the pull request using `gh pr create`. Stop if a step fails, the approved state changes, or the index already contains other changes. Report the actual outcome and pull request link.
