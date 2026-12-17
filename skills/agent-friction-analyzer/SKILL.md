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
5. **Draft bug reports**: For each significant issue, produce a structured bug report containing the symptom, log evidence, root cause category, and a concrete recommendation for how to fix it.

## Gotchas

- Do not confuse a user's vague prompt with a documentation defect.
- Avoid filing noisy, one-off bugs; focus on repeatable patterns that genuinely block agents.
