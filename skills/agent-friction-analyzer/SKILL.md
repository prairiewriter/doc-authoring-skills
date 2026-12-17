---
name: agent-friction-analyzer
description: Analyze AI agent action logs and chat histories to identify where agents hit friction, documentation gaps, or tooling walls, and file structured bug reports. Use when analyzing agent logs, troubleshooting agent failures, or running automated doc-gap discovery.
---
# Agent friction analyzer

Analyze agent interaction histories and action logs to surface recurring walls, documentation gaps, and harness issues, and turn them into actionable bug reports.

## When to use

- Reviewing batches of agent chat logs or action histories.
- Identifying documentation gaps that prevent AI agents from succeeding.
- Generating bug reports with fix recommendations from recurring log patterns.

## Input contract

Confirm that you have the agent action logs or chat histories (or representative batches). If no logs or failure records are provided, stop and ask for them rather than inventing log evidence.

## Steps

1. **Sample and read logs**: Review the provided agent action histories or chat logs. If the logs are large, process them in focused batches to avoid context overload.
2. **Identify friction points**: Spot where agents looped, failed, hallucinated parameters, or hit dead ends.
3. **Classify root cause**: Categorize each friction point as a documentation gap, harness or tooling issue, API quirk, or model limitation.
4. **Filter for signal**: Prioritize recurring patterns over isolated one-off errors.
5. **Draft bug reports**: For each significant issue, produce a structured bug report by using the output schema below. This skill drafts structured bug reports rather than modifying repository files in place.

## Output schema

For each recurring issue:

- **Title**: Concise summary of the friction point
- **Frequency and evidence**: Sanitized log snippet or count of occurrences
- **Root cause category**: `doc-gap` | `harness-tooling` | `api-quirk` | `model-limitation`
- **Proposed fix**: Concrete documentation or tooling change (or handoff to `doc-bug-triage` or `product-intelligence-friction`)
- **Unverified items**: Anything not provable from the logs alone

## Gotchas

- Do not confuse a user's vague prompt with a documentation defect.
- Avoid filing noisy, one-off bugs. Focus on repeatable patterns that genuinely block agents.
- **Privacy and sanitization**: Strip API keys, tokens, credentials, customer identifiers, and sensitive user prompts before quoting logs in bug reports.
