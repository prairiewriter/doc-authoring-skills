---
name: api-diagram-maintainer
description: Maintain, run, and repair scripts that generate large API tree diagrams linked to reference documentation. Use when updating API diagrams, troubleshooting diagram generation logs, or fixing broken diagram links.
---
# API diagram maintainer

Run and repair automated scripts that generate large API tree diagrams, inspect execution logs, and keep each element linked to its reference documentation.

## When to use

- Regenerating API tree diagrams after a release or API update.
- Debugging failures or broken links in diagram-generation scripts.
- Validating that diagram nodes match the current API reference.

## Input contract

Confirm that you have the diagram generation script (or its relevant section) and the execution logs or error output. If logs or script source are missing and required to diagnose the failure, pause and ask for them rather than guessing.

## Steps

1. **Run and inspect logs**: Run the diagram generation script (or review its provided output or logs) and capture any warnings, errors, or skipped elements.
2. **Diagnose issues**: Identify missing nodes, broken reference documentation links, renamed classes or methods, or script parsing failures.
3. **Repair and enhance**: Propose or apply targeted fixes to the script, data mapping, or diagram source to resolve each reported issue, and list anything that could not be verified. State clearly whether changes are proposed patches or applied edits.
4. **Verify output**: Confirm that newly added or renamed API elements appear correctly in the tree and link to valid reference documentation.

## Gotchas

- Treat deterministic scripts and probabilistic AI checks as complementary: use AI to diagnose log anomalies, repair mappings, and verify link integrity.
- Avoid manual edits to massive generated diagrams when fixing the underlying script keeps future runs clean.
