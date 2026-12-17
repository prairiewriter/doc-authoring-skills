---
name: changelist-clarity-review
description: Review incoming engineering changelists (CLs) for API documentation clarity, language, broken links, and phrasing before reference docs are regenerated. Use when a user shares a CL, PR diff, or code comments for a "shift left" doc review.
---
# Changelist clarity review

Shift documentation review left by evaluating engineering changelists for language, clarity, and phrasing before code merges and reference documentation regenerates.

## When to use

- Reviewing a changelist (CL) or pull request that touches API directories or source code comments.
- Running a periodic check on engineering changes before a release window.
- Catching unclear phrasing, typos, or broken links early.

## Input contract

Confirm that you have the CL or PR diff or modified docstrings and comments. Optionally accept a house style guide or terminology list. If you do not receive one, default to active voice, task-oriented phrasing, and sentence-case headings.

## Steps

1. **Read the diff**: Inspect all modified docstrings, comments, descriptions, and inline documentation in the changelist.
2. **Evaluate language and style**: Check for clarity, grammar, active voice, consistent terminology (against the provided style guide if available), accurate phrasing, and broken or malformed links. Skip code logic and programming correctness.
3. **Draft review comments**: Write concise, actionable, polite review comments by using the output schema below, provide a direct suggested rewrite where helpful, and note anything unverified. This skill provides advisory review comments and suggested rewrites rather than modifying source or documentation files in place unless explicitly requested.
4. **Summarize for sign-off**: Present the draft comments clearly so the writer can accept or discard each suggestion before posting.

## Output schema

Present each finding in a compact table or list:

| Location / Symbol | Issue | Suggested rewrite | Confidence and notes |
| :--- | :--- | :--- | :--- |

## Gotchas

- Do not critique code architecture, algorithms, or implementation details unless they directly break the public API documentation.
- Keep suggested rewrites concise and faithful to the engineer's technical intent.
- **Privacy and sanitization**: Do not echo API keys, tokens, credentials, internal secrets, or customer identifiers from diffs into review summaries.
