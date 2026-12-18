# Sample expected output: changelist-clarity-review

| Location / Symbol | Issue | Suggested rewrite | Confidence and notes |
| :--- | :--- | :--- | :--- |
| `docs/webhooks/verify-signature.md` (timestamp guidance) | Uses passive phrasing (`is sent ... by the platform`, `should be rejected by the receiver`) and mixes timestamp forwarding with rejection logic in one sentence. | `The platform includes a timestamp header in each webhook request. Reject requests with a timestamp older than 5 minutes.` | High. Preserves the 5-minute window and signature rejection rule. |
| `docs/webhooks/verify-signature.md` (payload link) | Relative link target changed from `/docs/webhooks/payloads.md` to `/docs/webhooks/payload-fields.md`. | `See [Webhook payload fields](/docs/webhooks/payload-fields.md) for field definitions.` | Medium. Confirm `/docs/webhooks/payload-fields.md` exists in the doc build before merging. |
