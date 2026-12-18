# DOC-310: Rate limit is documented incorrectly

The rate limits page says the API allows 60 requests per minute per key. Agents that stay under 60 never hit limits, but a user reports they sustain 90 requests per minute without errors and only see HTTP 429 above 100.

Affected page: `docs/api/rate-limits.md`
