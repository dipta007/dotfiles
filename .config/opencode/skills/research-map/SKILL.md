---
name: research-map
description: Use when the user or run prompt explicitly requests a research map, for example "/research-map", "update the research map", "log this decision on the research map", or "show the research map". Skip ordinary research progress.
---

# Research map

The map shows how a research project got where it is. A person who opens it should see, in under a minute, the questions the project asked, what each one found, which branches died, and what is being worked on now. It is a summary for humans, so **most events do not belong on it**. Your main job is to decide what is important enough to add.

- **Node = research question.** It has an ID (`Q1`, `Q2`, ...), a status, a one-line finding, the commit when it was opened, the commit when it was resolved, and linked docs.
- **Edge = decision.** It says why the project moved from one question to the next: "<result>, so <choice>".
- A node can have several parents (a backtrack, or two findings that lead to one question). The graph is always a DAG, because the script only adds edges into new nodes.

Statuses:

| Status | Meaning |
|---|---|
| `active` | Being worked on now. Usually one or two per project. |
| `open` | A real alternative that was named at a decision point, but not started. |
| `answered` | We learned the answer and we build on it. A negative answer is fine here if work continues from it. |
| `dead-end` | This line stops here. The finding says why. Dead ends stay on the map so later runs do not repeat them. |

## Files and tools

- Map file: `<repo>/research-map/map.json`. It is committed with the repo. Do not edit it by hand; use the script.
- Script: `uv run ~/.config/opencode/skills/research-map/scripts/research_map.py <command>` (standard library only; run it from the repo root).
- Viewer: run `view` to create an offline HTML snapshot. The local JSON is the source of truth. Keep older maps, their IDs, and their history. Ignore any legacy `viewer_url`. Never upload map data.

| Command | What it does |
|---|---|
| `init "<root question>" --title "<project name>"` | Creates the map with `Q1` as `active`. |
| `show` | Prints the map as short text, plus the last recorded commit and how many commits came after it. |
| `view` | Reads `research-map/map.json`, refreshes `research-map.html` inside the Git metadata directory, and prints its absolute path. |
| `ask "<question>" --from Q3 [--from Q5] --decision "<why>" [--status open]` | Adds a question (default `active`) with one edge from each parent. |
| `status Q3 answered --finding "<one line>"` | Changes status. `answered` and `dead-end` need a finding. It records HEAD as the resolve commit. |
| `link Q3 <repo path or URL> --title "<name>"` | Attaches a doc to a question. |

The script records the current `HEAD` when a question opens or resolves. It marks the hash as `dirty` if the working tree has changes outside `research-map/`. This skill never stages or commits files.

## Steps each time you are called

1. **Orient.** Run `show`. For a display request, run `view` if a map exists, report the path and stop. If no map exists, say so. For a creation or update request with no map, run `init`. Take the root question from the user, the run prompt, the README, or the project's `AGENTS.md`.
2. **Collect what happened** since the last recorded commit. Use the current conversation, `git log --oneline <last>..HEAD` (`show` prints this command), and any new result files or docs.
3. **Filter.** Apply the rules in the next section. Most calls end with zero or one change. "Nothing important since the last update" is a normal, correct outcome.
4. **Apply** the changes in this order: resolve the questions that finished (`status`), add new questions (`ask`), then attach docs (`link`). Run `show` again to check the result.
5. **Refresh the viewer.** Run `view` after a change. Include the printed path in your reply. If rendering fails, report the error and the saved JSON path.
6. **Report** in two or three lines: what you added or changed, and why. If you added nothing, say so in one line.

## What is important enough to add

Ask one question: **would this appear on a one-slide summary of how the project got here?** If not, leave it off. The map is useful because it is short. Every extra node makes the important ones harder to see.

**Add a question (`ask`) only if all three are true:**
1. Its answer is unknown and needs evidence: an experiment, an ablation, or an analysis.
2. Getting the answer takes real work. A five-minute check does not count.
3. The answer will change what the project does next.

**Add a decision (the `--decision` of a new question) when a result changes direction:** continue deeper, pivot, backtrack, or drop. Write it as "<result>, so <choice>", for example `SFT gain is only +2.1, so test whether RL teaches revision`.

**Update an existing node instead of adding one** when:
- A question got its answer: use `status Qn answered|dead-end --finding ...`.
- More evidence arrived for a question that is already answered: run `status` again with the same status and a better finding.
- Work on an `open` question starts: use `status Qn active`.

**Never add these as nodes.** They are how a question gets answered, not new questions:
- engineering tasks (implement X, refactor the loader, add logging)
- bugs, crashes, OOM errors, environment or cluster problems
- hyperparameter tuning, seeds, reruns, and sanity checks inside one question
- sub-steps that the same experiment answers (fold them into the parent's finding)
- ideas you noted but will not pursue (skip them, or add them as `open` only if they were a real alternative at a decision point)

**Budget:** a full day of automated work usually adds 0 to 3 questions. If you are about to add more than 3 in one call, you are logging tasks. Merge them, or keep only the ones that pass the one-slide test.

Examples:

| What happened | Action |
|---|---|
| Baseline run finished: 31.2 on GSM8K. The plan was always to beat it. | `status Q1 answered --finding "Baseline 31.2 on GSM8K"`. No new node, unless the result changes the plan. |
| Fixed a tokenizer bug that broke evaluation. | Nothing. |
| Swept learning rate; 3e-5 is best. | Nothing, or add it to the finding when the question resolves. |
| RL run collapsed from reward hacking, so the team drops RL and tries a learned critic. | `status Q2 dead-end --finding "Reward hacking after ~200 steps"`. Then `ask "Does a learned critic avoid reward hacking?" --from Q2 --decision "RL hacks the verifier, so replace it with a learned critic"`. |
| An analysis shows that the gain might be a data confound. | `ask "Is the gain from extra training tokens?" --from Q1 --decision "..."`. A confound check changes whether you can trust the result. |
| Wrote `docs/rl-collapse.md` explaining the failure. | `link Q2 docs/rl-collapse.md --title "RL collapse analysis"`. |

## Writing the text

The viewer shows nodes in small boxes, so keep the text short and specific.
- **Question:** a real question, under about 15 words, ending in `?`. Name the thing being tested: "Does a learned critic avoid reward hacking?", not "Critic experiments".
- **Finding:** one line with the number that settles it, and the metric and dataset if they matter: "33.3 to 36.0 on GSM8K, no hacking over 2k steps".
- **Decision:** "<result>, so <choice>", one line.
- **Doc title:** what the doc is, for example "RL collapse analysis" or "W&B: RL runs".

## Backtracking

When a branch fails, mark its node `dead-end` with the reason. Then add the next question with `--from` pointing at the node you are going back to. If the new question also builds on the dead-end's lesson, add `--from` for that node too. Never delete dead ends; they are what stop later runs from repeating them.

## Open the viewer

Open the printed HTML path in a browser. The snapshot contains project data and stays outside the working tree. After another `view`, reload the page. No server or sign-in is needed.

To inspect multiple projects, open `~/.config/opencode/skills/research-map/assets/viewer.html` or any snapshot. Choose **Open local JSON** and select each project's `research-map/map.json`. Reopening the same project ID refreshes that tab. These selections last until reload. External links open only when clicked.
