---
description: Audit a supplied paper and supporting material across five dimensions.
---

# Paper X-Ray Audit

Use only the manuscript, bibliography, code excerpts, and results supplied with this command. Do not scan the repository, run experiments, or execute evaluation scripts. Ask for missing material when needed, and record any checks you cannot perform. Do not review material to advance cryptanalysis or offensive research.

**Inputs**: $ARGUMENTS

## 1. Organize the supplied evidence

Identify the main manuscript and relevant sections, bibliography entries, result tables or logs, and any code excerpts. Keep exact section, file, or line references when available.

## 2. Run five independent checks

When the OpenCode `subagent` tool and its built-in `general` agent are available, launch five independent checks in parallel. Pass each child the relevant supplied material, the same read-only scope, and one of the tasks below. Ask each for findings rated HIGH, MEDIUM, or LOW. If delegation is unavailable or children cannot access the supplied material, run the checks in the current session.

1. **Numerical accuracy**: Trace dataset sizes, metric values, percentages, and counts to the supplied evidence. Flag mismatches and numbers with no source.
2. **Terminology consistency**: Compare technical terms across the supplied paper. Flag inconsistent names or meanings, unused definitions, and undefined terms.
3. **Code-paper alignment**: Compare each described method to any implementation excerpts supplied. Check hyperparameters, architecture, loss functions, and training procedures.
4. **Citation accuracy**: Check author names, venue, and year against DBLP or official publication records. Verify cited numerical claims in the source paper and flag any claim that cannot be confirmed.
5. **Evaluation integrity**: Review the supplied code and evidence for split leakage, off-by-one errors, micro versus macro aggregation, label and prediction alignment, zero-division cases, and inconsistencies in any supplied reproduction results.

## 3. Consolidate findings

Report under **X-Ray Audit Results**, grouped by **HIGH** (must fix before submission), **MEDIUM** (should address), and **LOW** (nice to have). For each finding, include the audit dimension, exact location if known, source evidence, and suggested fix. List checks that could not be completed.

## 4. Offer verified fixes

For HIGH findings with a clear correction, show the exact manuscript location, current wording, and verified replacement. Ask for explicit confirmation before editing.
