---
name: product-intelligence-friction
description: Analyze recurring agent friction logs to uncover missing product capabilities and turn them into product enhancement recommendations for PMs. Use when looking for product gaps in agent logs, preparing feedback for product managers, or moving from doc fixes to product strategy.
---
# Product intelligence from friction

Turn recurring agent failures into strategic product insights by identifying what users wanted to build and where the product itself fell short.

## When to use

- Mining agent friction logs for product gaps rather than just documentation issues.
- Preparing data-backed enhancement recommendations for product managers.
- Identifying recurring unmet user intents.

## Input contract

Confirm that you have agent friction logs, failure clusters, or user session records with multiple occurrences. If you only have isolated single events or no logs, state that clearly and ask for recurring log data before making product recommendations.

## Steps

1. **Filter for capability gaps**: Separate issues caused by missing or awkward product features from issues caused purely by missing documentation.
2. **Cluster recurring patterns**: Group similar failures together and ignore isolated one-offs.
3. **Articulate user intent**: For each cluster, describe what the user or agent was trying to accomplish.
4. **Draft PM recommendations**: Present each pattern by using the output schema below. This skill drafts product recommendations for review rather than modifying product specs or repository files in place.

## Output schema

For each recurring capability gap:

- **Pattern**: Short name for the recurring gap
- **User intent**: What the user or agent tried to accomplish
- **Evidence**: Sanitized count or summary of occurrences
- **Product gap**: Why existing capabilities fell short
- **Proposed enhancement**: Concrete feature or UX recommendation
- **Unverified items**: Assumptions requiring PM or engineering validation

## Gotchas

- Escalate only recurring patterns. One-off edge cases dilute credibility with product managers.
- Frame findings around user goals and agent success rather than generic complaints.
- **Privacy and sanitization**: Remove internal URLs, API tokens, credentials, and customer identifiers from any evidence shared with product teams.
