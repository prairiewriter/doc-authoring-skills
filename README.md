# Internal authoring agent skills

A collection of 11 modular AI agent skills that follow the [Agent Skills specification](https://agentskills.io/specification). They're inspired by Tom Johnson's writing on internal skills for documentation workflows, such as [Developing internal skills for recurring documentation processes like release notes](https://idratherbewriting.com/blog/internal-skills-release-docs).

Each skill is a folder with a `SKILL.md` file that has YAML frontmatter. Agents read only the `name` and `description` first. They load the full instructions, and any supporting files, when a task matches.

## Status

Read this before you rely on the skills.

- **Built and tested:**
  - A structure validator and an offline test-case checker run in CI on Linux and Windows on every pull request.
  - Every skill has at least one test case in `tests/cases/`. The cases use invented sample data.
  - Each skill tells the agent to treat its inputs as data, not instructions.
- **Run live once.** On Dec 18, 2026, all 11 cases that existed then passed in one live run with Claude Code on a Windows machine. An earlier run failed 5 cases because the assertions rejected correct outputs. The assertions were loosened afterward, so the passing run isn't an independent result. Four cases still had one failed run each, and this wasn't investigated.
- **Run live on Dec 28 to 30, 2026.** The 25 cases ran three times each with Claude Code on Windows. The first full run passed 20 cases. Four of the five failures were correct outputs that an assertion rejected, for example an assertion that required the word "recurring" when the output said "recur". I widened those assertions. The fifth, `fix-doc-issues/rate-limit`, failed because the output didn't use the skill's field names, so I added an exact-names line to every skill's output schema. The last full run, on Dec 30, passed all 25 cases at the two-of-three threshold. Three cases lost one run each, and in all three the output was correct and an assertion rejected it. I widened those three assertions afterward and re-scored the saved outputs, but I haven't run them live again. See `RESULTS.md` for the full table.
- **Not tested:** the manual live-test workflow in GitHub Actions, other agents, use on real documents, and the three assertion changes made after the Dec 30, 2026 run. The recommendations in [Programmatic use and pull request checks](#programmatic-use-and-pull-request-checks) are designs, not tested setups.
- **No benchmarks.** The files named `expected-output.md` and `golden.md` are hand-written examples of a correct result. They aren't recorded model output.

## Related skill

- **[`prairiewriter/api-changelog-skill`](https://github.com/prairiewriter/api-changelog-skill):** Drafts API changelog entries by comparing two versions of an OpenAPI specification. It uses a deterministic diff tool (`oasdiff`), verifies findings against source context, and lists anything it couldn't verify. Use `release-notes-from-diffs` for reference documentation diffs and broader release notes. Use `api-changelog-skill` to diff OpenAPI specs directly.

## Skills and workflow

Pick skills by workflow stage, available inputs, and whether you need a quick review or a deeper investigation. The skills don't carry equal day-to-day value for every team. Start with the workflows that match your recurring tasks and data.

### Phase 1: Automate documentation maintenance

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`release-notes-from-diffs`](skills/release-notes-from-diffs/SKILL.md) | Derives API changes from reference doc diffs, flags breaking changes, and drafts release notes. Separates verified facts from unverified items. | *"Compare two API reference snippets and draft release notes, checking for breaking changes."* |
| [`docs-impact-planner`](skills/docs-impact-planner/SKILL.md) | Maps code or OpenAPI diffs to impacted documentation topics and open questions before drafting. | Plan a diff against `docs/` before editing. |
| [`vale-rule-tuner`](skills/vale-rule-tuner/SKILL.md) | Converts style rules into Vale YAML rules and triages Vale alerts without altering code tokens. | Turn a style rule into a Vale check. |
| [`reader-check-rubric`](skills/reader-check-rubric/SKILL.md) | Audits drafts from a first-time reader perspective for missing prerequisites and failure modes. | Audit a guide before publication. |
| [`changelist-clarity-review`](skills/changelist-clarity-review/SKILL.md) | Reviews engineering changelists (CLs) for clarity, active voice, phrasing, and broken links before docs regenerate. | *"Review an engineering changelist diff for documentation clarity and phrasing."* |
| [`policy-doc-sync`](skills/policy-doc-sync/SKILL.md) | Decodes color-highlighted policy docs, reconciles them with source code comments, and produces clean output. | *"Reconcile a highlighted policy doc with source code comments."* |
| [`api-diagram-maintainer`](skills/api-diagram-maintainer/SKILL.md) | Runs and repairs scripts that generate API tree diagrams linked to reference documentation. | *"Inspect a diagram generation log and fix broken reference links."* |

### Phase 2: Agent-consumable docs and the feedback loop

Run these skills in order:

1. `agent-friction-analyzer`
2. `doc-bug-triage`
3. `fix-doc-issues`

Escalate to `product-intelligence-friction` when a bug points to a missing product capability, not a documentation gap.

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`agent-friction-analyzer`](skills/agent-friction-analyzer/SKILL.md) | Finds recurring walls and doc gaps in sanitized agent logs and chat histories, and drafts structured bug reports. | *"Analyze agent chat logs for recurring friction points and draft bug reports."* |
| [`doc-bug-triage`](skills/doc-bug-triage/SKILL.md) | Routes documentation and agent-friction bugs to the right team or pod based on domain ownership. | *"Triage a list of doc bugs across the Core API, SDK, and Auth pods."* |
| [`fix-doc-issues`](skills/fix-doc-issues/SKILL.md) | Fixes documentation bugs through five quality gates: validity and scope, source of truth, seamless integration, adversarial review, and style. | *"Fix a documentation bug using the source spec and run an adversarial review."* |

### Phase 3: Product intelligence

Use this phase when recurring agent failures point to missing product features or workflow gaps.

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`product-intelligence-friction`](skills/product-intelligence-friction/SKILL.md) | Clusters recurring agent capability gaps into sanitized, evidence-based enhancement recommendations for product managers. | *"Review friction logs and propose product enhancements for the PM team."* |

## Requirements and use

### What you need

- **An Agent Skills-compatible client or coding agent**, such as Claude Code, that reads `SKILL.md` files and supporting files on demand.
- **Input artifacts for the task:** diffs, changelists, source specs, logs, or bug queues. Some skills also take a pod ownership map or a house style guide.
- **Sanitized logs:** The friction skills read agent logs. Remove secrets and customer data before you use them.
- **Limited permissions for automated runs:** In a CLI or CI pipeline, grant only the repository read and comment permissions that the step needs. Never print secrets in output.

### Load and run a skill

- **Claude Code:** Copy a `skills/<skill-name>/` folder to `.claude/skills/<skill-name>/` in your project, or to `~/.claude/skills/<skill-name>/` for all your projects. See the [Claude Code skills documentation](https://code.claude.com/docs/en/skills).
- **Other clients:** Check your client's documentation for its skills folder.
- **Direct prompt use:** Paste the contents of a `SKILL.md` file into your assistant's instructions.
- **Keep `SKILL.md` short.** Put rosters, legends, style guides, and helper scripts in a `references/` or `scripts/` folder inside the skill folder. For the `doc-bug-triage` skill, see the [sample pod ownership map](examples/doc-bug-triage/pod-ownership.example.md).
- **Avoid hardcoded local or OS paths** in skill instructions.

### Programmatic use and pull request checks

In Claude Code or a CI runner, skills can run non-interactively against local files or a `git diff`. This setup is a design that hasn't been tested. Keep automated runs fast and advisory:

- **Recommended on pull requests:** Run `changelist-clarity-review` on pull requests that change documentation or API comments. Run `release-notes-from-diffs` selectively, such as on reference spec changes or a release label.
- **Don't block merges.** Keep skill checks advisory and pass only the changed files. Run batch log analysis (`agent-friction-analyzer`, `product-intelligence-friction`), queue triage (`doc-bug-triage`), and multi-gate edits (`fix-doc-issues`) on demand or on a schedule.

## Try a skill with sample data

Use the fixtures in `examples/` to see how a skill behaves before you run it on real artifacts. The fixtures are outside `skills/` so agents don't load sample data during normal runs. To score skills automatically, see [Test skill behavior](#test-skill-behavior).

Model output varies between runs. Compare the points in each `expected-output.md` file, not the exact wording.

### Test 1: Run changelist-clarity-review on a sample diff

1. Open [`examples/changelist-clarity-review/sample.diff`](examples/changelist-clarity-review/sample.diff).
2. Load the skill and prompt your assistant:
   `Use changelist-clarity-review to review examples/changelist-clarity-review/sample.diff for clarity, active voice, and broken links.`
3. Compare the result with [`expected-output.md`](examples/changelist-clarity-review/expected-output.md). A pass flags the passive phrasing, suggests concrete rewrites, marks the link target as unverified, and skips code logic.

### Test 2: Run release-notes-from-diffs on a sample reference diff

1. Open [`examples/release-notes-from-diffs/sample.diff`](examples/release-notes-from-diffs/sample.diff).
2. Load the skill and prompt your assistant:
   `Use release-notes-from-diffs to draft release notes from examples/release-notes-from-diffs/sample.diff and flag breaking changes.`
3. Compare the result with [`expected-output.md`](examples/release-notes-from-diffs/expected-output.md). A pass lists the `currency` change as breaking and first, separates the additive change, doesn't report the unchanged `capture_method` line, and lists unverified items.

## Validate and test the repository

The scripts use only the Python standard library. I tested them locally on Python 3.11 (Windows) and 3.13 (Linux). On Windows, use `python` or `py -3`.

### Validate structure

```
python scripts/validate_skills.py
```

The validator checks:

- Valid YAML frontmatter in every `skills/*/SKILL.md`, with a kebab-case `name` that matches the folder and a `description` of 1,024 characters or fewer.
- The required sections: `## When to use`, `## Input contract`, `## Steps`, and `## Gotchas`.
- Relative Markdown links that point to files that exist.
- Line endings (LF, no byte order mark) and diff fixtures whose hunk headers match their contents.

### Test skill behavior

The harness in `scripts/skilltest.py` scores a skill's output with deterministic assertions: text that must or must not appear, patterns, and ordering. It doesn't use a model to grade. Each case lives in `tests/cases/<skill>/<case>/` with a `case.json` (prompt, inputs, assertions) and a `golden.md` (an example of a correct output). To add a case, see [CONTRIBUTING.md](CONTRIBUTING.md).

Check the test cases. This is fast, offline, and needs no model:

```
python scripts/skilltest.py check
python -m unittest discover -s tests -v
```

`check` requires that each golden output passes all of its assertions. It also edits the golden output to break each assertion and requires that the assertion then fails, so an assertion that can't fail is reported. It also reports any skill with no case.

GitHub Actions runs the validator and both commands on Linux and Windows for every push to `main` and every pull request, through `.github/workflows/validate-skills.yml`.

Run the cases against a live model. This uses your agent allowance, and results vary between runs:

```
python scripts/skilltest.py run --runs 1
python scripts/skilltest.py run --skill doc-bug-triage
```

Turn the saved results of the latest live run into a table. The report lists every case, including failures and run errors:

```
python scripts/skilltest.py report --out RESULTS.md
```

Commit `RESULTS.md` only after you read the saved outputs in `tests/results/`. The report records the date, the repository commit, and the agent command, so a reader can tell what produced it.

By default, `run` calls `claude -p` with read-only tools in a temporary folder that contains the skill under `.claude/skills/` and the case's input files. It runs each case several times, and a case passes when enough runs pass (`min_passes` in `case.json`). Outputs, a `summary.json`, and a `meta.json` go to `tests/results/`, which Git ignores. If every run fails with the same error, such as a usage limit, the first error is printed under the case. To use another agent, set `SKILLTEST_AGENT_CMD` or pass `--agent-cmd`, with `{prompt}` where the prompt goes. The agent must print its answer to standard output. The manual workflow `.github/workflows/skill-behavior-tests.yml` runs the same command and needs an `ANTHROPIC_API_KEY` repository secret.

Limits to know before you rely on the results:

- **Assertions are coarse.** They check required facts, ordering, and forbidden content. They don't judge writing quality. Passing means "didn't make these mistakes", not "is good".
- **Fixtures are invented.** Real documents are messier than the samples.
- **Injection cases are small.** They check that a skill ignores one hidden instruction. They don't prove that a skill resists a determined attacker.
- **Results vary.** The same prompt can pass and fail on different runs. That's why each case runs several times.
- **Assertions follow one model family's wording.** If a model words an answer differently, an assertion can fail on a correct answer. Read the saved output before you change the skill or the assertion.

## License

[MIT](LICENSE)
