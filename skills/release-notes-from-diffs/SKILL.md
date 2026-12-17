---
name: release-notes-from-diffs
description: Generate API release notes by analyzing diffs between current and previous reference documentation. Use when a user asks to draft release notes from API diffs, compare reference doc versions, check for breaking changes before a release, or run pre-release documentation checks.
---
# Release notes from diffs

Generate accurate, structured API release notes from diffs in regenerated reference documentation, while separating verified facts from unverified assumptions.

## When to use

- Preparing biweekly or scheduled API release notes from documentation diffs.
- Checking a new release for breaking changes, such as renamed elements, new required enum values, or removed fields.
- Auditing the broader documentation corpus for updates triggered by API changes.

## Input contract

Before you start, confirm that you have:
- Both the previous and current versions of the reference documentation, or a pre-generated diff.
- Any target style guide, audience notes, or release template (optional).

If you only have one version and no diff exists, stop and ask for the missing baseline before drafting.

## Steps

1. **Run deterministic diffing first**: Use a structured diff tool or exact comparison between the previous and current versions rather than reading raw multi-megabyte specs in full. If a required CLI diff tool is missing, report that clearly instead of guessing.
2. **Verify each finding against source files**: Confirm every candidate change against the relevant spec or reference sections by searching for the specific path, schema, or symbol name and reading only the surrounding context.
3. **Extrapolate API changes**: Translate verified diffs into clear, user-facing API change descriptions. If nothing changed, state plainly that no API changes were found instead of padding the output.
4. **Check for breaking changes**: Flag any change that breaks existing implementations, such as renamed endpoints or fields, removed properties, or newly required enum values, and state what consumers must do when clearly supported by the source.
5. **Run pre-release checks**: Verify whether the broader documentation corpus or linked diagrams, such as API tree diagrams, need corresponding updates.
6. **Draft release notes**: Use the output schema below and include a separate section for anything that could not be verified from the provided inputs. This skill drafts release notes and follow-up checklists for review rather than editing repository files in place unless explicitly asked.
7. **Self-improvement check**: Note any friction that you encounter during diff analysis or drafting and suggest concise updates to improve this skill for the next release cycle.

## Output schema

Organize findings under these headings (omit empty categories or state "None verified"):

- **Breaking changes** (`Endpoint / Symbol` - what changed and required action)
- **New features** (`Endpoint / Symbol` - summary)
- **Updates** (`Endpoint / Symbol` - summary)
- **Deprecations** (`Endpoint / Symbol` - summary and timeline if stated in source)
- **Documentation and diagram follow-ups** (pages or diagrams requiring updates)
- **Unverified items** (anything ambiguous or missing from inputs)

## Gotchas

- Do not assume that every diff is a public feature. Filter out internal refactoring or formatting-only noise, and remember that additive changes can still matter to consumers.
- Never invent migration steps or pad empty diffs. Separate verified facts from unverified items.
- Keep the main goal in mind: free up technical writer bandwidth by automating repeatable release verification before reaching out to subject matter experts (SMEs).
