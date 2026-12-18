# Internal authoring agent skills

A collection of 8 modular AI agent skills that follow the [Agent Skills specification](https://agentskills.io/specification). They're inspired by Tom Johnson's writing on internal skills for documentation workflows, such as [Developing internal skills for recurring documentation processes like release notes](https://idratherbewriting.com/blog/internal-skills-release-docs).

Each skill is a folder with a `SKILL.md` file that has YAML frontmatter. Agents read only the `name` and `description` first. They load the full instructions, and any supporting files, when a task matches.

## Status

Read this before you rely on the skills.

- **Every skill has at least one test case** in `tests/cases/`, and the cases use invented sample data. Two skills (`release-notes-from-diffs` and `changelist-clarity-review`) also have realistic diff fixtures in `examples/`.
- **The repository has no recorded live runs or evaluation results.** The test harness is verified only against stub agents. Each case's `golden.md` is a hand-written example of a correct output, not recorded model output.
- **Run `python scripts/validate_skills.py` to check structure** and `python scripts/skilltest.py check` to check the test cases. Neither one shows how well a skill works with a real model. For that, see [Test skill behavior](#test-skill-behavior).

## Related skill

- **[`prairiewriter/api-changelog-skill`](https://github.com/prairiewriter/api-changelog-skill):** Drafts API changelog entries by comparing two versions of an OpenAPI specification. It uses a deterministic diff tool (`oasdiff`), verifies findings against source context, and lists anything it couldn't verify. Use `release-notes-from-diffs` for reference documentation diffs and broader release notes. Use `api-changelog-skill` to diff OpenAPI specs directly.

## Skills and workflow

Pick skills by workflow stage, available inputs, and whether you need a quick review or a deeper investigation. The skills don't carry equal day-to-day value for every team. Start with the workflows that match your recurring tasks and data.

### Phase 1: Automate documentation maintenance

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`release-notes-from-diffs`](skills/release-notes-from-diffs/SKILL.md) | Derives API changes from reference doc diffs, flags breaking changes, and drafts release notes. Separates verified facts from unverified items. | *"Compare two API reference snippets and draft release notes, checking for breaking changes."* |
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

In Claude Code or a CI runner, skills can run non-interactively against local files or a `git diff`. Keep automated runs fast and advisory:

- **Recommended on pull requests:** Run `changelist-clarity-review` on pull requests that change documentation or API comments. Run `release-notes-from-diffs` selectively, such as on reference spec changes or a release label.
- **Don't block merges.** Keep skill checks advisory and pass only the changed files. Run batch log analysis (`agent-friction-analyzer`, `product-intelligence-friction`), queue triage (`doc-bug-triage`), and multi-gate edits (`fix-doc-issues`) on demand or on a schedule.

## Quick test walkthrough

Use the fixtures in `examples/` to see how a skill behaves before you run it on real artifacts. The fixtures are outside `skills/` so agents don't load sample data during normal runs.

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

## Validate the repository

Run the structural validator before you open a pull request:

```
python3 scripts/validate_skills.py
```

On Windows, use `python` or `py -3`. The script uses only the Python standard library. It checks:

- Valid YAML frontmatter in every `skills/*/SKILL.md`, with a kebab-case `name` that matches the folder and a `description` of 1,024 characters or fewer.
- The required sections: `## When to use`, `## Input contract`, `## Steps`, and `## Gotchas`.
- Relative Markdown links that point to files that exist.
- Line endings (LF, no byte order mark) and diff fixtures whose hunk headers match their contents.

GitHub Actions runs the same check on every push to `main` and every pull request, through `.github/workflows/validate-skills.yml`.

## Test skill behavior

The harness in `scripts/skilltest.py` scores a skill's output with deterministic assertions: text that must or must not appear, patterns, and ordering. It doesn't use a model to grade. Each case lives in `tests/cases/<skill>/<case>/` with a `case.json` (prompt, inputs, assertions) and a `golden.md` (an example of a correct output).

Check the test cases. This is fast, offline, and needs no model:

```
python scripts/skilltest.py check
python -m unittest discover -s tests -v
```

`check` requires that each golden output passes all of its assertions. It also edits the golden output to break each assertion and requires that the assertion then fails, so an assertion that can't fail is reported. It also reports any skill with no case. GitHub Actions runs both commands on every pull request.

Run the cases against a live model. This costs usage, and results vary between runs:

```
python scripts/skilltest.py run
python scripts/skilltest.py run --skill doc-bug-triage --runs 5
```

By default, `run` calls `claude -p` in a temporary folder that contains the skill under `.claude/skills/` and the case's input files. It runs each case several times, and a case passes when enough runs pass (`min_passes` in `case.json`). Outputs and a `summary.json` go to `tests/results/`, which Git ignores. To use another agent, set `SKILLTEST_AGENT_CMD` or pass `--agent-cmd`, with `{prompt}` where the prompt goes. The agent must print its answer to standard output. The manual workflow `.github/workflows/skill-behavior-tests.yml` runs the same command and needs an `ANTHROPIC_API_KEY` repository secret.

Limits to know before you rely on the results:

- **Live runs are untested.** The default agent command, its flags, and the live workflow haven't been run against a real model. Run one case first and read the saved output.
- **Assertions are coarse.** They check required facts, ordering, and forbidden content. They don't judge writing quality. Passing means "didn't make these mistakes", not "is good".
- **Fixtures are invented.** Real documents are messier than the samples.
- **Results vary.** The same prompt can pass and fail on different runs. That's why each case runs several times.
- **The assertions follow one model family's wording.** If a model words an answer differently, an assertion can fail on a correct answer. Read the saved output before you change the skill or the assertion.

## License

[MIT](LICENSE)
