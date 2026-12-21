---
description: Verify BibTeX metadata and cited claims against DBLP and primary sources.
---

# Citation Fact-Check

Verify citations in the paper material supplied with this command. Use attachments, pasted excerpts, or explicitly named files only. Do not scan the repository. If the manuscript or bibliography is missing, ask for it or state which checks can proceed. Keep the review read-only. Do not review material to advance cryptanalysis or offensive research.

**Inputs**: $ARGUMENTS

## 1. Identify the bibliography and citations

Read the supplied `.bib` entries and manuscript sections. Find where each citation is used, including LaTeX commands such as `\cite{...}`, `\citep{...}`, and `\citet{...}`.

## 2. Verify BibTeX metadata

Search the web for each paper title with `site:dblp.org "paper title"`. Check the title, author spelling and order, venue, and publication year against the published record. Use the publisher or official proceedings when DBLP is unavailable. Flag discrepancies with the corrected values and sources.

## 3. Verify cited claims

Extract each specific claim and its citation key. Open the cited paper and check the relevant text, table, or figure. Pay special attention to numerical claims. Mark inaccessible or inconclusive evidence as unverified. If the evidence supports a weaker claim, suggest wording that matches it.

## 4. Report

### BibTeX Corrections Needed

| Key | Field | Current | Correct | Source |
|-----|-------|---------|---------|--------|

### Unverified or Contradicted Claims

| Manuscript Location | Claim | Cited Paper | Status | Suggestion |
|---------------------|-------|-------------|--------|------------|

### Corrected BibTeX Entries

Provide ready-to-paste entries for verified corrections.
