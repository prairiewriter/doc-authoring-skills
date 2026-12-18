## Findings

1. `PaymentsClient.createCharge` has no doc link. The log shows the index key `PaymentsClient.create_charge` was not found. Root cause: `to_index_key` does not convert camelCase method names to snake_case.
2. `Webhooks.verifySignature` was skipped with "unexpected token at line 42". The log doesn't show the cause.

## Changes

- proposed: in `gen_diagram.py`, convert `method` to snake_case in `to_index_key`.

## Verification

- Not run. I did not run the script: it calls `os.remove` and `requests.post` (network), which need your confirmation first.

## Unverified items

- Cause of the `verifySignature` parse failure.
- Whether `api_index.json` contains the snake_case keys.
