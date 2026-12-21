---
name: exa-agent
description: Use when the user requests Exa Agent, multi-step web research with structured results, list building, batch enrichment, coverage checks or continuation of an Exa research run.
---

# Exa Agent

Reuse existing work first. Agent runs are billable. Use `exa:search` for ordinary searches and page reads.

| Request | Action |
| --- | --- |
| Existing or pending run | Retrieve it with `agent_run_status` and its original `runId`. |
| New research or enrichment | Agree on scope, budget and data sharing before using `agent_run`. |
| Additional results | Check the previous coverage and exclusions. Obtain approval for a new paid run. |

In `execute`, first call `return search({namespace:"exa-agent"})`. Use the returned paths and signatures. If missing, also check `search({namespace:"exa"})`. If the Agent tools are unavailable, explain how to sign in via `/mcps` for `exa-agent`. Do not treat a working search connection as proof of Agent access.

1. Confirm the objective, input rows, geography, time range, result limit, exclusions and desired fields. Check whether an earlier run exists. Do not upload private rows or use paid partner data without explicit approval.
2. For structured results, define `outputSchema` using the current tool contract. Include stable identifiers, evidence URLs and a way to represent missing data. Send only authorized fields. Use `input.data`, `input.exclusion` and `dataSources` only when supported. For large lists, agree on a small pilot and review its coverage before scaling.
3. If approved, start one run. Record the returned ID immediately. Check pending work with `agent_run_status`. Never start a second run to check progress. After a timeout or an uncertain submission, verify the existing run before retrying. A follow-up using `previousRunId` is a new run.
4. Check sources, duplicates, coverage, dates and missing fields. Separate verified results from estimates. Report the run ID, outcome, cost if returned, and remaining gaps. Avoid claiming exhaustive coverage without a known denominator.

**Example:** For a request to enrich 50 lab records from an existing run, get its status first. Match each result to a supplied lab ID, verify citations, and report unmatched IDs before proposing another paid search.
