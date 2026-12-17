---
name: fix-doc-issues
description: Fix documentation bugs using structured technical writing quality gates including validity checks, source-of-truth alignment, seamless content flow, and adversarial review. Use when resolving doc bugs, updating existing docs from bug reports, or verifying proposed doc edits.
---
# Fix Doc Issues

Resolve documentation bugs rigorously using quality gates that enforce technical accuracy, cohesive flow, and verification before publishing.

## When to Use

- Fixing a reported documentation bug or agent-friction issue.
- Updating existing pages without leaving awkwardly bolted-on callouts.
- Reviewing proposed documentation edits with an adversarial quality check.

## Input Contract

Confirm you have the bug report, the target doc file/section, and access to an authoritative source of truth (API spec, source code, or official behavior note). Optionally accept a house style guide or terminology list.

## Steps

1. **Gate 1 - Validity and scope check**: Decide whether this bug should even be fixed in docs. If the root cause is a missing product feature or software defect, stop and escalate to engineering or `product-intelligence-friction` instead of writing a doc workaround.
2. **Gate 2 - Source of truth**: Identify the authoritative source (API spec, source code, or official product behavior) to verify the fix before writing, using targeted lookups rather than loading massive files wholesale.
3. **Gate 3 - Seamless integration**: Integrate the update naturally into the existing structure and flow of the page. Do not just drop a random callout box in an unrelated spot.
4. **Gate 4 - Adversarial review**: Switch to a fresh, skeptical reviewer mindset and challenge every decision: Does the fix actually resolve the bug? Could it mislead a human or agent? Is anything assumed without proof?
5. **Gate 5 - Style, language, and SME sign-off**: Check phrasing, active voice, task-oriented structure, and terminology against the house style guide (or sentence-case headings and consistent API terms if none is provided). Note any before-and-after verification test, list anything that could not be verified, and identify the right SME to review (for example, from source file history) if domain sign-off is needed.
6. **Self-improvement check**: Record any friction encountered while executing the fix so the skill can be refined over time.

## Gotchas

- Never patch a documentation page like an isolated sticker; blend the edit into the surrounding section so the whole page reads coherently.
- Always verify against a source of truth before drafting prose and call out anything unverified.
- Do not paper over genuine product bugs with documentation prose; escalate them cleanly.
