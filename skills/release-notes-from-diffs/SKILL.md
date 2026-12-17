---
name: release-notes-from-diffs
description: Generate API release notes by analyzing diffs between current and previous reference documentation. Use when a user asks to draft release notes from API diffs, compare reference doc versions, check for breaking changes before a release, or run pre-release documentation checks.
---
# Release Notes from Diffs

Generate accurate, structured API release notes directly from diffs in regenerated reference documentation, while explicitly separating verified facts from unverified assumptions.

## When to Use

- Preparing bi-weekly or scheduled API release notes from documentation diffs.
- Checking a new release for breaking changes (renamed elements, new required enum values, removed fields).
- Auditing the broader documentation corpus for updates triggered by API changes.

## Input Contract

Before starting, confirm you have:
- Both the previous and current versions of the reference documentation (or a pre-generated diff).
- Any target style guide, audience notes, or release template (optional).

If only one version is provided and no diff exists, stop and ask for the missing baseline before drafting.

## Steps

1. **Run deterministic diffing first**: Use a structured diff tool or exact comparison between the previous and current versions rather than trying to eyeball raw multi-megabyte specs in full. If a required CLI diff tool is missing, report that clearly instead of guessing.
2. **Verify each finding against source files**: Confirm every candidate change against the relevant spec or reference sections by searching for the specific path, schema, or symbol name and reading only the surrounding context.
3. **Extrapolate API changes**: Translate verified diffs into clear, user-facing API change descriptions. If nothing changed, state plainly that no API changes were found instead of padding the output.
4. **Check for breaking changes**: Flag any change that breaks existing implementations (such as renamed endpoints or fields, removed properties, or newly required enum values) and state what consumers must do when clearly supported by the source.
5. **Run pre-release checks**: Verify whether the broader documentation corpus or linked diagrams (such as API tree diagrams) need corresponding updates.
6. **Draft release notes**: Use the output schema below and include a separate section for anything that could not be verified from the provided inputs.
7. **Self-improvement check**: Note any friction encountered during the diff analysis or drafting process and suggest concise updates to improve this skill for the next release cycle.

## Output Schema

Organize findings under these headings (omit empty categories or state "None verified"):

- **Breaking Changes** (`Endpoint / Symbol` - what changed and required action)
- **New Features** (`Endpoint / Symbol` - summary)
- **Updates** (`Endpoint / Symbol` - summary)
- **Deprecations** (`Endpoint / Symbol` - summary and timeline if stated in source)
- **Doc / Diagram Follow-ups** (pages or diagrams requiring updates)
- **Unverified Items** (anything ambiguous or missing from inputs)

## Gotchas

- Do not assume every diff is a public feature; filter out internal refactoring or formatting-only noise, and remember additive changes can still matter to consumers.
- Never invent migration steps or pad empty diffs; explicitly separate verified facts from unverified items.
- Remember the larger goal: free up technical writer bandwidth by automating repeatable release verification before reaching out to SMEs.
