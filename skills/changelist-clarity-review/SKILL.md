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

## Input Contract

Confirm you have the CL/PR diff or modified docstrings/comments. Optionally accept a house style guide or terminology list (if none is provided, default to active voice, task-oriented phrasing, and sentence-case headings).

## Steps

1. **Read the diff**: Inspect all modified docstrings, comments, descriptions, and inline documentation in the changelist.
2. **Evaluate language and style**: Check for clarity, grammar, active voice, consistent terminology (against the provided style guide if available), accurate phrasing, and broken or malformed links. Skip code logic and programming correctness.
3. **Draft review comments**: Write concise, actionable, polite review comments using the output schema below, providing a direct suggested rewrite where helpful and noting anything unverified.
4. **Summarize for sign-off**: Present the draft comments clearly so the writer can quickly accept or discard each suggestion before posting.

## Output Schema

Present each finding in a compact table or list:

| Location / Symbol | Issue | Suggested Rewrite | Confidence / Notes |
| :--- | :--- | :--- | :--- |

## Gotchas

- Do not critique code architecture, algorithms, or implementation details unless they directly break the public API documentation.
- Keep suggested rewrites concise and faithful to the engineer's technical intent.
- **Privacy / sanitization**: Do not echo API keys, tokens, credentials, internal secrets, or customer identifiers from diffs into review summaries.
