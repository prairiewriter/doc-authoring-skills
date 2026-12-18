---
name: changelist-clarity-review
description: Review incoming engineering changelists (CLs) for API documentation clarity, language, broken links, and phrasing before reference docs are regenerated. Use when a user shares a CL, PR diff, or code comments for a "shift left" doc review.
license: MIT
---
# Changelist clarity review

Review documentation language in an engineering changelist (CL) or pull request (PR) before it merges and before reference documentation regenerates.

## When to use

- Reviewing a CL or PR that changes API directories, docstrings, or source code comments.
- Running a periodic check on engineering changes before a release window.
- Catching unclear phrasing, typos, or broken links early.

## Input contract

Confirm that you have the CL or PR diff, or the modified docstrings and comments. Optionally accept a house style guide or terminology list. If you don't get one, default to active voice, task-oriented phrasing, and sentence-case headings.

## Steps

1. **Read the diff.** Inspect every modified docstring, comment, description, and documentation file in the changelist.
2. **Evaluate language and style.** Check clarity, grammar, active voice, consistent terminology (against the style guide, if provided), and accurate phrasing. Skip code logic and programming correctness.
3. **Check links.** For each added or changed link, search the repository or build output for the target. If you can't check it, mark the finding **Unverified**. Don't report a link as broken without evidence.
4. **Draft review comments.** Use the output schema. Write concise, actionable, polite comments. Give a suggested rewrite where it helps. Order findings by risk: possible technical inaccuracy first, then clarity, then style.
5. **Present for sign-off.** Present the comments so the writer can accept or discard each one before posting. Don't modify source or documentation files unless asked.

## Output schema

Present each finding in a table:

| Location / Symbol | Issue | Suggested rewrite | Confidence and notes |
| :--- | :--- | :--- | :--- |

Use **High**, **Medium**, or **Unverified** for confidence, and explain anything below High.

## Gotchas

- Don't critique code architecture, algorithms, or implementation unless it directly breaks the public API documentation.
- Keep rewrites faithful to the engineer's technical intent. If a rewrite could change the meaning, say so in the notes and ask the author.
- **Privacy and sanitization:** Don't copy API keys, tokens, credentials, internal secrets, or customer identifiers from diffs into review comments.
