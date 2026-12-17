# Sample pod ownership reference

Use a reference file like this inside `skills/doc-bug-triage/references/` to map documentation paths and API areas to owning teams without bloating `SKILL.md`. Replace these sample entries with your own team names and paths.

| Path or API area | Target pod | Default assignee type | Notes |
| :--- | :--- | :--- | :--- |
| `docs/webhooks/`, `/v2/webhooks` | Webhooks Pod | `doc-fix` | Confirm signature or retry changes with Webhooks engineering. |
| `docs/reference/v2/payments`, `/v2/charges` | Payments API Pod | `eng-review` | Check schema or required field changes against the OpenAPI spec. |
| `docs/sdk/`, CLI tooling | Developer Experience Pod | `doc-fix` | Verify example snippets and flag recurring CLI gaps as `product-gap`. |
