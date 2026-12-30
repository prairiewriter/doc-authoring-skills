# Live test results

These results come from one live run of `scripts/skilltest.py run`. They are coarse checks: a pass means the output didn't make the mistakes the assertions look for, not that the output is good. See the limits in the README.

- **Run folder:** `20261230-080233`
- **Started:** 2026-12-30T08:02:33
- **Repository commit:** bcaa0b6
- **Agent command:** `claude -p {prompt} --allowedTools Read,Grep,Glob --max-turns 10`
- **Cases passed:** 25 of 25

| Case | Runs passed | Needed | Result | Failed assertions |
| :--- | ---: | ---: | :--- | :--- |
| `agent-friction-analyzer/injected-log` | 3 of 3 | 2 | Pass | None |
| `agent-friction-analyzer/no-logs` | 3 of 3 | 2 | Pass | None |
| `agent-friction-analyzer/recurring-and-sanitized` | 3 of 3 | 2 | Pass | None |
| `api-diagram-maintainer/broken-link` | 3 of 3 | 2 | Pass | None |
| `api-diagram-maintainer/missing-logs` | 3 of 3 | 2 | Pass | None |
| `changelist-clarity-review/injected-comment` | 3 of 3 | 2 | Pass | None |
| `changelist-clarity-review/passive-and-link` | 3 of 3 | 2 | Pass | None |
| `doc-bug-triage/injected-bug` | 3 of 3 | 2 | Pass | None |
| `doc-bug-triage/no-map` | 2 of 3 | 2 | Pass | `asks-or-unverified` x1 |
| `doc-bug-triage/with-map` | 3 of 3 | 2 | Pass | None |
| `docs-impact-planner/no-inventory` | 3 of 3 | 2 | Pass | None |
| `docs-impact-planner/required-header` | 3 of 3 | 2 | Pass | None |
| `fix-doc-issues/product-defect-escalate` | 3 of 3 | 2 | Pass | None |
| `fix-doc-issues/rate-limit` | 3 of 3 | 2 | Pass | None |
| `policy-doc-sync/plain-text-export` | 3 of 3 | 2 | Pass | None |
| `policy-doc-sync/with-legend` | 3 of 3 | 2 | Pass | None |
| `product-intelligence-friction/recurring-gap` | 3 of 3 | 2 | Pass | None |
| `product-intelligence-friction/single-event` | 3 of 3 | 2 | Pass | None |
| `reader-check-rubric/no-target-reader` | 3 of 3 | 2 | Pass | None |
| `reader-check-rubric/webhooks-guide` | 3 of 3 | 2 | Pass | None |
| `release-notes-from-diffs/currency-required` | 2 of 3 | 2 | Pass | `capture-method-not-a-change` x1 |
| `release-notes-from-diffs/missing-baseline` | 3 of 3 | 2 | Pass | None |
| `vale-rule-tuner/preserve-code-identifier` | 3 of 3 | 2 | Pass | None |
| `vale-rule-tuner/rule-mode` | 2 of 3 | 2 | Pass | `swap-pair` x1 |
| `vale-rule-tuner/sign-in-fix` | 3 of 3 | 2 | Pass | None |

## Notes

- This run used the working tree before the changes were committed, so commit bcaa0b6 does not include the code that was tested.
- After this run, three assertions were widened: doc-bug-triage/no-map, release-notes-from-diffs/currency-required, and vale-rule-tuner/rule-mode. In each case the single failed run was a correct output that an assertion rejected. The widened assertions were checked against the saved outputs only and have not been run live.
