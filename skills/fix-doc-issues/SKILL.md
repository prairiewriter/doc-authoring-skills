---
name: fix-doc-issues
description: Fix documentation bugs using structured technical writing quality gates including validity checks, source-of-truth alignment, seamless content flow, and adversarial review. Use when resolving doc bugs, updating existing docs from bug reports, or verifying proposed doc edits.
---
# Fix doc issues

Resolve documentation bugs by using quality gates that enforce technical accuracy, cohesive flow, and verification before publishing.

## When to use

- Fixing a reported documentation bug or agent-friction issue.
- Updating existing pages without leaving awkwardly placed callouts.
- Reviewing proposed documentation edits with an adversarial quality check.

## Input contract

Confirm that you have the bug report, the target documentation file or section, and access to an authoritative source of truth (API specification, source code, or official behavior note). Optionally accept a house style guide or terminology list.

## Steps

1. **Gate 1 - Validity and scope check**: Decide whether to fix this bug in documentation. If the root cause is a missing product feature or software defect, stop and escalate to engineering or `product-intelligence-friction` instead of writing a documentation workaround.
2. **Gate 2 - Source of truth**: Identify the authoritative source (API specification, source code, or official behavior note) to verify the fix before writing, using targeted lookups rather than reading large files in full.
3. **Gate 3 - Seamless integration**: Integrate the update into the existing structure and flow of the page. Do not drop a callout box in an unrelated spot.
4. **Gate 4 - Adversarial review**: Switch to a skeptical reviewer mindset and challenge each decision: Does the fix resolve the bug? Could it mislead a human or agent? Is anything assumed without proof?
5. **Gate 5 - Style, language, and SME sign-off**: Check phrasing, active voice, task-oriented structure, and terminology against the house style guide (or sentence-case headings and consistent API terms if none is provided). Note any before-and-after verification test, list anything that could not be verified, and identify the right SME to review (for example, from source file history) if domain sign-off is needed. State clearly whether you are presenting a proposed edit for review or updating files directly.
6. **Self-improvement check**: Note any friction that you encounter while applying the fix so the skill can be refined over time.

## Gotchas

- Never patch a documentation page like an isolated note. Blend the edit into the surrounding section so the whole page reads coherently.
- Always verify against a source of truth before drafting prose and call out anything unverified.
- Do not cover up product bugs with documentation prose. Escalate them cleanly.
