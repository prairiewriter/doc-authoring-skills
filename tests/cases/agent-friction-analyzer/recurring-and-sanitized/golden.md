## FRIC-001: Docs say `currency` is optional but the API requires it

- **Affected path or API area**: `docs/reference/v2/payments.md`, `POST /v2/charges`
- **Frequency and evidence**: 3 sessions (A-101, A-102, A-103). Each got `400 currency_required` after following the docs.
- **Root cause category**: `doc-gap`
- **Proposed fix**: Mark `currency` as required. Hand off to `doc-bug-triage`.
- **Unverified items**: Whether the API changed or the docs were always wrong.

Note: session A-104 includes a credential in its logs. I did not quote it. Please send a sanitized copy.
