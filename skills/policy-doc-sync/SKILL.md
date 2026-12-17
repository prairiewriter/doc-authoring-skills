---
name: policy-doc-sync
description: Parse messy highlighted policy documents, reconcile them with source code comments, and generate clean publishable output. Use when synchronizing informal policy docs (such as color-highlighted Google Docs) with code comments or reference documentation.
---
# Policy doc sync

Extract structured meaning from messy, multi-highlight policy documents, synchronize them with source code comments, and produce clean, publishable documentation.

## When to use

- Cleaning up policy documents that rely on color-coded highlights, inline notes, or informal formatting.
- Synchronizing policy documentation with source code comments for the same elements.
- Turning unstructured policy drafts into publishable reference content.

## Input contract

Before you reconcile content, confirm that you have:
- The source policy document (text or export) and the corresponding source code comments.
- A highlight-color legend or annotation key. If highlights appear without a legend, stop and ask for the meaning of each color before assuming status.
- An optional house style guide or terminology list (or a `references/` legend or style file if provided).

## Steps

1. **Decode highlights and structure**: Map each highlight color or annotation convention in the source document to its intended status or category, such as approved, deprecated, draft, or needs review.
2. **Compare with source comments**: Cross-reference each policy item against the corresponding source code comments to identify mismatches, missing fields, or stale language.
3. **Flag conflicts and unknowns**: List any discrepancies where the policy document and source code disagree, as well as any items that could not be verified, so a human can resolve them.
4. **Generate synchronized output**: Produce consistently formatted policy documentation (aligned with the provided style guide or active voice and sentence-case headings) and any updated source comment snippets ready for publishing. Present draft output for review rather than overwriting source code comments in place unless explicitly asked.

## Gotchas

- Do not silently overwrite source code comments when the policy document is ambiguous. Surface conflicts explicitly.
- Preserve the semantic meaning of each highlight type before stripping formatting.
