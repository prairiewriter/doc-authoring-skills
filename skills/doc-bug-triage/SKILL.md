---
name: doc-bug-triage
description: Route documentation and agent-friction bugs to the right team or pod based on domain ownership. Use when triaging a backlog of doc bugs, assigning issues across product pods, or prioritizing automated bug reports.
---
# Doc bug triage

Sort incoming documentation and agent-friction bugs and route each one to the correct team or pod.

## When to use

- Triaging a queue of newly filed documentation bugs or automated agent-friction reports.
- Mapping issues to specific product areas, APIs, or engineering pods.
- Deciding whether to route a bug to another team or handle it directly in documentation.

## Input contract

Confirm that you have:
- The list or queue of bugs to triage.
- The team or pod ownership mapping (such as `references/pod-ownership.md` or an inline team list).

If you do not have an ownership map, stop and ask for it (or label suggested owners as unverified guesses for human confirmation).

## Steps

1. **Review the bug list**: Inspect each bug's title, affected API or documentation path, and symptom.
2. **Determine ownership**: Match each issue to the responsible team or pod by using the provided team or domain mapping (or note if ownership is unclear). For attribution or history checks, inspect the actual source or relevant history rather than self-healing or generated artifacts alone.
3. **Assess urgency and actionability**: Flag bugs that are easy to fix directly in documentation (handoff to `fix-doc-issues`) versus those that require engineering clarification or product enhancement (handoff to `product-intelligence-friction`).
4. **Output routing table**: Present a clear table mapping each bug to its target pod, recommended assignee type, next skill or workflow, and a one-line rationale. This skill produces a routing recommendation rather than modifying bug trackers or files in place.

## Output schema

| Bug or ID | Target pod | Assignee type (`doc-fix` or `eng-review` or `product-gap`) | Next workflow | Rationale |
| :--- | :--- | :--- | :--- | :--- |

## Gotchas

- Engineering pods easily ignore automated bugs unless they are clearly prioritized and include concise evidence.
- When ownership is ambiguous, flag the bug for confirmation rather than guessing.
