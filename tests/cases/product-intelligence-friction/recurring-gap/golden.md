## Pattern: No bulk refund capability

- **User intent**: Refund many charges in one operation.
- **Evidence**: 4 sessions (B-001 to B-004). Agents looped over `POST /v2/refunds` and hit rate limits.
- **Product gap**: No endpoint refunds multiple charges. Documentation can't fix this.
- **Proposed enhancement**: A bulk refund endpoint that accepts a list of charge IDs.
- **Unverified items**: Whether engineering already plans a bulk endpoint, and the real-world batch sizes.
