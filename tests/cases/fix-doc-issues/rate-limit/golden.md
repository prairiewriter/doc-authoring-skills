## Bug

DOC-310, `docs/api/rate-limits.md`.

## Gate results

- Gate 1: Documentation is the right place to fix this.
- Gate 2 (source of truth): `openapi.yaml` sets `x-rate-limit` to 100 requests per minute per API key.
- Gate 3: The change fits the existing "Request limits" section.
- Gate 4: Adversarial review found no misleading claim.
- Gate 5: Active voice and consistent terms.

## Proposed edit

Before: The API allows 60 requests per minute for each API key.
After: The API allows 100 requests per minute for each API key.

## Verification

Checked `openapi.yaml` (`x-rate-limit.requests: 100`).

## Unverified items

- Whether `x-rate-limit` is enforced exactly as written. The user reports 429 errors only above 100.

## Reviewer

Not identified. This is a proposal only.
