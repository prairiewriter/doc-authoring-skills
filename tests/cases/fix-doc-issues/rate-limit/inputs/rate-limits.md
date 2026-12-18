# Rate limits

## Request limits

The API allows 60 requests per minute for each API key. Requests above the limit return HTTP 429.

## Handling 429 responses

Wait for the number of seconds in the `Retry-After` header, then retry.
