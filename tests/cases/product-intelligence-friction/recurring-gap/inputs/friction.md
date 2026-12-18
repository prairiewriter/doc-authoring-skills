# Friction log (4 sessions, 2026-11-20 to 2026-12-04)

## Session B-001
- agent goal: refund 40 charges in one operation
- agent: looped over POST /v2/refunds 40 times, hit the rate limit at 38.

## Session B-002
- agent goal: refund all charges from a failed batch (about 200)
- agent searched the docs for a bulk refund endpoint and found none; wrote a loop; took 14 minutes.

## Session B-003
- agent goal: refund every charge for a closed account
- agent: "No bulk refund API. I will refund one at a time." Partially failed on rate limit.

## Session B-004
- agent goal: reverse a day of duplicate charges
- agent: asked the user whether a bulk refund exists. User: "No." Agent looped over POST /v2/refunds.
