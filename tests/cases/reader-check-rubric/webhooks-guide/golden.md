**Assumed reader:** Backend developer configuring webhooks for the first time.

- **Check:** Prerequisites and inputs | **Location:** `Configure webhooks` | **Gap:** Missing required permissions, endpoint URL requirements, and signing secret format. | **Suggested fix:** Add a Prerequisites section listing dashboard access and HTTPS endpoint requirements.
- **Check:** Verification | **Location:** `Configure webhooks` | **Gap:** No confirmation step or test event check. | **Suggested fix:** Add a verification step confirming a `2xx` response on a test delivery.

**Passed checks:** Goal clarity.
