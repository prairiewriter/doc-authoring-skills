## Impacted topics

| Topic or file path | Reason for update | Risk | Confidence |
| :--- | :--- | :--- | :--- |
| `docs/guides/idempotency.md` | `Idempotency-Key` header changed from optional to required on payments endpoint. | breaking | high |
| `docs/api/payments.md` | Request parameter contract updated for `idempotency_key`. | breaking | high |

## Ignored changes

- No unrelated internal refactoring or test-only hunks were present in this fixture.

## Open questions for engineering

1. Does the API return a specific `400` error code when `Idempotency-Key` is omitted?
