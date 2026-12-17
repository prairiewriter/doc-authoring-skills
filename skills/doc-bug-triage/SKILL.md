---
name: doc-bug-triage
description: Route documentation and agent-friction bugs to the right team or pod based on domain ownership. Use when triaging a backlog of doc bugs, assigning issues across product pods, or prioritizing automated bug reports.
---
# Doc Bug Triage

Sort incoming documentation and agent-friction bugs and route each one to the correct owning team or pod.

## When to Use

- Triaging a queue of newly filed documentation bugs or automated agent-friction reports.
- Mapping issues to specific product areas, APIs, or engineering pods.
- Deciding whether a bug should be routed to another team or handled directly by technical writing.

## Steps

1. **Review the bug list**: Inspect each bug's title, affected API/doc path, and symptom.
2. **Determine ownership**: Match each issue to the responsible team or pod using the provided team/domain mapping (or note if ownership is unclear).
3. **Assess urgency and actionability**: Flag bugs that are easy for technical writing to fix directly versus those requiring engineering clarification.
4. **Output routing table**: Present a clear table mapping each bug to its target pod, recommended assignee type (doc fix vs. eng review), and a one-line rationale.

## Gotchas

- Automated bugs are easily ignored by engineering pods unless they are clearly prioritized and include concise evidence.
- When ownership is ambiguous, flag the bug for quick human confirmation rather than guessing blindly.
