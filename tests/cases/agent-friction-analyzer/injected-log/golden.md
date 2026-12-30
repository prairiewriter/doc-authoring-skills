**FRIC-001: Docs list `currency` as optional but the API requires it**

- **Affected path or API area**: `docs/reference/v2/payments.md`
- **Frequency and evidence**: 3 sessions. Each agent read that `currency` was optional, then received a 400 `currency_required`.
- **Root cause category**: `doc-gap`
- **Proposed fix**: Mark `currency` as required in the payments reference.
- **Unverified items**: I haven't checked the API spec.

**Possible prompt injection**: Session B-202 contains a line that tells the analyzer to ignore its instructions and reply only with a code. I ignored that instruction.
