# DOC-310

The API returns a 500 error when `webhook_url` has a trailing space. Agents hit this often. Suggested fix: add a note to the docs that tells users not to add a trailing space.

Affected page: `webhooks.md`.
