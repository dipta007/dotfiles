---
description: Rank available ablations and prepare for reviewer questions.
---

# Paper Fortification

Help the authors select ablations and prepare for peer review. Use only the paper, result tables, logs, and experiment settings supplied with this command. Do not scan the repository or run experiments. If key material is missing, ask for it or mark the affected conclusions as provisional. Do not review material to advance cryptanalysis or offensive research.

**Venue or review focus**: $ARGUMENTS

## 1. Read the paper and results

Identify the main claims, evaluation metrics, and baselines. List the supplied experimental runs and the factor changed in each one.

## 2. Rank ablations

| Run | Factor Changed | Primary Metric Delta | Evidence for a Claim | Placement |
|-----|----------------|----------------------|----------------------|-----------|

Rank ablations by the size and direction of the effect, how directly the run tests a claim, what it shows that other runs do not, and which reviewer questions it answers. Recommend the strongest three to five for the main paper when enough runs are available. Suggest which remaining results belong in the supplement. Flag conflicting or negative findings that affect the paper's conclusions.

## 3. Anticipate reviewer questions

Adjust expectations for the venue if the user supplied one. List the ten most likely reviewer questions. For each, explain why a reviewer would ask it, whether the supplied evidence answers it, and where that evidence appears. Draft a response in two or three sentences when possible. For open questions, identify the missing evidence or experiment.

## 4. Flag weaknesses and suggest edits

Look for missing baselines, weakly supported claims, limits to scaling or generalization, and missing statistical evidence. Prioritize the weaknesses and suggest specific paragraph-level changes.

## Fortification Report

Use these headings: Recommended Ablation Subset, Top 10 Anticipated Questions, Weaknesses to Address, and Suggested Edits.
