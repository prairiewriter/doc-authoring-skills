---
name: changelist-clarity-review
description: Review incoming engineering changelists (CLs) for API documentation clarity, language, broken links, and phrasing before reference docs are regenerated. Use when a user shares a CL, PR diff, or code comments for a "shift left" doc review.
---
# Changelist Clarity Review

Shift documentation review left by evaluating engineering changelists for language, clarity, and phrasing before code is merged and reference docs are generated.

## When to Use

- Reviewing a changelist (CL) or pull request touching API directories or source code comments.
- Running a periodic check on engineering changes before a release window.
- Catching muddled phrasing, typos, or broken links early.

## Steps

1. **Read the diff**: Inspect all modified docstrings, comments, descriptions, and inline documentation in the changelist.
2. **Evaluate language only**: Check for clarity, grammar, consistent terminology, accurate phrasing, and broken or malformed links. Skip code logic and programming correctness.
3. **Draft review comments**: Write concise, actionable, polite review comments for each issue found, providing a direct suggested rewrite where helpful.
4. **Summarize for sign-off**: Present the draft comments clearly so the writer can quickly accept or discard each suggestion before posting.

## Gotchas

- Do not critique code architecture, algorithms, or implementation details unless they directly break the public API documentation.
- Keep suggested rewrites concise and faithful to the engineer's technical intent.
