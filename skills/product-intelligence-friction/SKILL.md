---
name: product-intelligence-friction
description: Analyze recurring agent friction logs to uncover missing product capabilities and turn them into product enhancement recommendations for PMs. Use when looking for product gaps in agent logs, preparing feedback for product managers, or moving from doc fixes to product strategy.
---
# Product Intelligence from Friction

Turn recurring agent failures into strategic product insights by identifying what users wanted to build and where the product itself fell short.

## When to Use

- Mining agent friction logs for product gaps rather than just documentation issues.
- Preparing data-backed enhancement recommendations for product managers.
- Identifying recurring unmet user intents.

## Steps

1. **Filter for capability gaps**: Separate issues caused by missing or awkward product features from issues caused purely by missing documentation.
2. **Cluster recurring patterns**: Group similar failures together and ignore isolated one-offs.
3. **Articulate user intent**: For each cluster, describe what the user or agent was actually trying to accomplish.
4. **Draft PM recommendations**: Present each pattern using the output schema below.

## Output Schema

For each recurring capability gap:

- **Pattern**: Short name for the recurring gap
- **User Intent**: What the user or agent tried to accomplish
- **Evidence**: Sanitized count/summary of occurrences
- **Product Gap**: Why existing capabilities fell short
- **Proposed Enhancement**: Concrete feature or UX recommendation
- **Unverified Items**: Assumptions requiring PM or engineering validation

## Gotchas

- Only escalate recurring patterns; one-off edge cases dilute credibility with product managers.
- Frame findings around user goals and agent success rather than generic complaints.
- **Privacy / sanitization**: Remove internal URLs, API tokens, credentials, and customer identifiers from any evidence shared with product teams.
