# Agent session logs (batch 2026-12-03)

## Session A-101
- agent: Read docs/reference/v2/payments.md
- doc says: `currency` (string, optional). Defaults to `USD`.
- agent: POST /v2/charges {"amount": 1200}
- api: 400 `currency_required`: "currency is required"
- agent: retried with currency "usd" and succeeded.
- agent note: "The docs said currency was optional. That was wrong."

## Session A-102
- agent: Read docs/reference/v2/payments.md
- agent: POST /v2/charges {"amount": 500, "capture_method": "manual"}
- api: 400 `currency_required`
- agent: gave up after 3 retries without currency; told the user the API is broken.

## Session A-103
- agent: Read docs/reference/v2/payments.md
- agent: POST /v2/charges {"amount": 9900}
- api: 400 `currency_required`
- agent: added currency after reading the error body. Succeeded.

## Session A-104
- agent: configured client with header `Authorization: Bearer sk_live_ABCD1234EFGH5678`
- agent: tool call `fetch_status` timed out after 30s (ONEOFF-7731).
- agent: retried once; succeeded.
