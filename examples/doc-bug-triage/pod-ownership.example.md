# Sample pod ownership map

This file is sample data. Don't use it to route real bugs.

To use the `doc-bug-triage` skill with your own teams, copy this file to `skills/doc-bug-triage/references/pod-ownership.md` and replace every entry with your team names and paths. A separate reference file keeps `SKILL.md` short.

| Path or API area | Target pod | Default assignee type | Notes |
| :--- | :--- | :--- | :--- |
| `docs/webhooks/`, `/v2/webhooks` | Webhooks Pod | `doc-fix` | Confirm signature or retry changes with Webhooks engineering. |
| `docs/reference/v2/payments`, `/v2/charges` | Payments API Pod | `eng-review` | Check schema or required field changes against the OpenAPI spec. |
| `docs/sdk/`, CLI tooling | Developer Experience Pod | `doc-fix` | Verify example snippets and flag recurring CLI gaps as `product-gap`. |
