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

## Steps

1. **Gate 1 - Validity check**: Decide whether this bug should even be fixed. Confirm it represents a real gap or error rather than an invalid request or out-of-scope change.
2. **Gate 2 - Source of truth**: Identify the authoritative source (API spec, source code, or official product behavior) to verify the fix before writing.
3. **Gate 3 - Seamless integration**: Integrate the update naturally into the existing structure and flow of the page. Do not just drop a random callout box in an unrelated spot.
4. **Gate 4 - Adversarial review**: Switch to a fresh, skeptical reviewer mindset and challenge every decision: Does the fix actually resolve the bug? Could it mislead a human or agent? Is anything assumed without proof?
5. **Gate 5 - Language and SME sign-off**: Check phrasing and style consistency, note any before-and-after verification test, and identify the right SME to review (for example, from file history) if domain sign-off is needed.
6. **Self-improvement check**: Record any friction encountered while executing the fix so the skill can be refined over time.

## Gotchas

- Never patch a documentation page like an isolated sticker; blend the edit into the surrounding section so the whole page reads coherently.
- Always verify against a source of truth before drafting prose.
