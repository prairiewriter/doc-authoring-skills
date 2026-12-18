# Sample expected output: release-notes-from-diffs

A correct run contains the following points. Wording can differ.

## Breaking changes

- **`POST /v2/charges` (`currency`)**: Changed `currency` from optional (defaulting to `USD`) to required. Update requests to always pass a three-letter ISO currency code.

## New features

- **`POST /v2/charges` (`statement_descriptor`)**: Added an optional `statement_descriptor` parameter for custom customer statement text.

## Updates

- None verified in the provided diff.

## Deprecations

- None verified.

## Documentation and diagram follow-ups

- Check tutorials or quickstarts for `POST /v2/charges` to ensure examples pass `currency` explicitly.

## Unverified items

- Whether `statement_descriptor` has character-length limits or character restrictions is not shown in the diff.
- The diff doesn't say when the `currency` change takes effect or whether older API versions keep the default.

## Checks for this sample

- `capture_method` is an unchanged context line. It must not appear as a change.
- `currency` appears under **Breaking changes**, listed before the new feature.
- No migration steps beyond "always pass `currency`" are invented.
