---
name: agent-friction-analyzer
description: Analyze AI agent action logs and chat histories to identify where agents hit friction, documentation gaps, or tooling walls, and file structured bug reports. Use when analyzing agent logs, troubleshooting agent failures, or running automated doc-gap discovery.
---
# Agent Friction Analyzer

Analyze agent interaction histories and action logs to surface recurring walls, documentation gaps, and harness issues, then turn them into actionable bug reports.

## When to Use

- Reviewing batches of agent chat logs or action histories.
- Identifying documentation gaps that prevent AI agents from succeeding.
- Generating bug reports with fix recommendations from recurring log patterns.

## Steps

1. **Sample and read logs**: Review the provided agent action histories or chat logs. If the logs are large, process them in focused batches to avoid context overload.
2. **Identify friction points**: Spot where agents looped, failed, hallucinated parameters, or hit dead ends.
3. **Classify root cause**: Categorize each friction point as a documentation gap, harness/tooling issue, API quirk, or model limitation.
4. **Filter for signal**: Prioritize recurring patterns over isolated one-off errors.
5. **Draft bug reports**: For each significant issue, produce a structured bug report using the output schema below.

## Output Schema

For each recurring issue:

- **Title**: Concise summary of the friction point
- **Frequency / Evidence**: Sanitized log snippet or count of occurrences
- **Root Cause Category**: `doc-gap` | `harness-tooling` | `api-quirk` | `model-limitation`
- **Proposed Fix**: Concrete documentation or tooling change (or handoff to `doc-bug-triage` / `product-intelligence-friction`)
- **Unverified Items**: Anything not provable from the logs alone

## Gotchas

- Do not confuse a user's vague prompt with a documentation defect.
- Avoid filing noisy, one-off bugs; focus on repeatable patterns that genuinely block agents.
- **Privacy / sanitization**: Strip API keys, tokens, credentials, customer identifiers, and sensitive user prompts before quoting logs in bug reports.
