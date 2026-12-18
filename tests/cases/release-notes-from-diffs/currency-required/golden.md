# Release notes

## Breaking changes

- **`POST /v2/charges` (`currency`)**: `currency` changed from optional (default `USD`) to required. Pass a three-letter ISO code on every request.

## New features

- **`POST /v2/charges` (`statement_descriptor`)**: Added an optional `statement_descriptor` parameter.

## Unverified items

- Length limits for `statement_descriptor` are not shown in the diff.
