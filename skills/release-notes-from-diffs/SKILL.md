---
name: release-notes-from-diffs
description: Generate API release notes by analyzing diffs between current and previous reference documentation. Use when a user asks to draft release notes from API diffs, compare reference doc versions, check for breaking changes before a release, or run pre-release documentation checks.
---
# Release Notes from Diffs

Generate accurate, structured API release notes directly from diffs in regenerated reference documentation, reducing reliance on manual SME follow-ups.

## When to Use

- Preparing bi-weekly or scheduled API release notes from documentation diffs.
- Checking a new release for breaking changes (renamed elements, new required enum values, removed fields).
- Auditing the broader documentation corpus for updates triggered by API changes.

## Steps

1. **Extract diffs**: Compare the current regenerated API reference documentation against the previous release version to identify every added, modified, or removed element.
2. **Extrapolate API changes**: Translate raw documentation diffs into clear, user-facing API change descriptions.
3. **Check for breaking changes**: Flag any change that breaks existing implementations (such as renamed endpoints/fields, removed properties, or newly required enum values).
4. **Run pre-release checks**: Verify whether the broader documentation corpus or linked diagrams (such as API tree diagrams) need corresponding updates.
5. **Draft release notes**: Organize changes into a scannable release notes format grouped by category (Breaking Changes, New Features, Updates, Deprecations).
6. **Self-improvement check**: Note any friction encountered during the diff analysis or drafting process and suggest concise updates to improve this skill for the next release cycle.

## Gotchas

- Do not assume every diff is a public feature; filter out internal refactoring or formatting-only noise.
- Always surface breaking changes prominently at the top of the release notes.
- Remember the larger goal: free up technical writer bandwidth by automating repeatable release verification before reaching out to SMEs.
