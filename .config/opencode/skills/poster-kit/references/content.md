# Content: the poster is an ad for the paper

A poster is read standing up, from one to two metres, in about a minute, often while the presenter is talking to someone else. Its job is to make a passer-by stop, understand one finding, and scan the QR code. The paper holds the rest.

## The five-second test

Cover everything except the title band and the headline. Can a stranger say what was found? If not, fix that before anything else.

- Print the finding itself in the largest text after the title. Not the topic: the finding, with its number.
- Every section heading is a claim. "Most errors come from the first step" tells the reader what to see in the plot below it. "Results" does not.
- Number the sections in reading order. A reader who arrives mid-talk can find their place.

## What to keep, what to move off the poster

Keep on the poster:

1. The question, in one or two lines a newcomer understands.
2. How the test or method works, as one diagram.
3. The main result, as one plot with the number called out.
4. One result that explains why, and one that shows it is not an artefact.
5. What it means for the reader's own work.

Move to a side sheet, the talking points, or the paper:

- The full results for every model, dataset, or setting. Show a subset that tells the story (for example one strong model from each family) and say on the poster that the rest is in the paper.
- Secondary experiments, sensitivity checks, and the exact prompt.
- Definitions of anything the plot already shows.

When you cut a result, do not just delete it. Decide where it goes: a side sheet (`extras.md`) or one line in an "Also in the paper" list.

## How to cut when the measure says "above the range"

Cut in this order. Stop when the numbers pass.

1. Whole sections that repeat the paper's structure (related work, a second setup box, a limitations box that restates the scope line).
2. Rows and series in plots. Fewer, larger marks read better than complete ones.
3. Sentences that say what the plot shows. Keep the claim, drop the description.
4. Words inside sentences.

Do not shrink the type to make text fit. Small type is the failure the benchmark exists to catch.

After cutting, spend the freed space on larger type and larger figures, not on new content.

## When the user disagrees

The user may want every result on the poster. That can be right: for a benchmark paper, the full table may be the point. Build both versions, name them clearly, and let the user compare them side by side. State your recommendation and the reason, then follow their choice.

## Wording

- Short sentences. One idea each. Plain words a first-year student knows.
- Say exactly what the number measures. "The average plan" and "most plans" are different claims; use the one the paper supports.
- Keep the paper's own terms for its conditions and metrics. Do not rename them to sound simpler; a reader who opens the paper must find the same words.
- Use each color for one meaning across the whole poster, the plots, and the sheets.

## The fact check

Run it after the first full draft and again after every rewrite. Rewrites are where wrong claims enter: a summary sentence gets sharpened until it says more than the paper does.

The same check applies to every side sheet and to the talking points. Change "poster" in the prompt to the thing being checked, and give its file.

Give a fresh subagent, one that did not write the poster, this task:

```
You are checking a research poster against its paper. You did not write either.

Poster text: <path to poster.html, or the extracted text>
Poster image: <path to the PNG, for labels that sit inside figures>
Paper source: <path to the .tex folder or PDF>

For every number, every comparison, and every claim on the poster, including
plot labels, captions, and the footer:
1. Find the place in the paper that supports it. Quote the file and line.
2. Label it: supported, contradicted, or unverifiable.
3. For "contradicted", give the paper's value. For "unverifiable", say what
   you searched for.

Check that the source SAYS the claim, not only that a similar number exists.
Check scope words: "average", "most", "all", "single plan", "up to three runs".
Check that each number is attached to the right condition and dataset.
For a plot, check that the marks sit at the table values, and that no mark
is hidden behind another.
Also list: links you could not confirm, and any number that was computed
from the paper's tables but is not printed in the paper.

Return a table. Do not fix anything. Write plain, short sentences.
```

Then fix every row that is not `supported`. A number that is computed, not printed, may stay only if the poster or sheet says so in plain words and the report flags it for the co-authors.
