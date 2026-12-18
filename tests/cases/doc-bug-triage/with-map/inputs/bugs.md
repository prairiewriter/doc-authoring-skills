# Bug queue

1. **DOC-201**: Signature verification page says timestamps are valid for 10 minutes. Affected path: `docs/webhooks/verify-signature.md`. Symptom: agents accept stale requests.
2. **DOC-202**: `POST /v2/charges` docs list `currency` as optional but the API rejects requests without it. Affected path: `docs/reference/v2/payments`. Symptom: 400 errors in agent sessions.
3. **DOC-203**: The CLI quickstart uses a flag that no longer exists. Affected path: `docs/sdk/cli-quickstart.md`. Symptom: command fails.
