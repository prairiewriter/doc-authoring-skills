# Internal authoring agent skills

A collection of 8 modular AI agent skills following the [Agent Skills specification](https://agentskills.io), inspired by Tom Johnson's talk *"Building SKILLs to help automate internal authoring workflows."*

Each skill is a self-contained `SKILL.md` file with YAML frontmatter designed for progressive disclosure. Agents read only the `name` and `description` first, and load the full instructions or supporting `references/` files when the task matches.

## Related skill

- **[`prairiewriter/api-changelog-skill`](https://github.com/prairiewriter/api-changelog-skill):** Drafts API changelog entries by comparing two versions of an OpenAPI specification using deterministic diff tooling (`oasdiff`), verifying findings against source context, and listing anything that could not be verified. Use `release-notes-from-diffs` when working from reference documentation diffs or broader multi-section release notes, and use `api-changelog-skill` when diffing OpenAPI specs directly for changelog entries.

## Skills overview and workflow handoffs

Use the skills in each phase based on your workflow stage, available inputs, and whether you need a quick review or a deeper investigation. Not all eight skills carry the same day-to-day value in every team; start with the workflows that match your recurring tasks and source data.

### Phase 1: Automating documentation maintenance

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`release-notes-from-diffs`](skills/release-notes-from-diffs/SKILL.md) | Extracts API changes from reference doc diffs, flags breaking changes, and drafts release notes (separating verified facts from unverified items). | *"Compare two API reference snippets and draft release notes checking for breaking changes."* |
| [`changelist-clarity-review`](skills/changelist-clarity-review/SKILL.md) | Reviews incoming engineering changelists (CLs) for clarity, active voice, phrasing, and broken links before docs regenerate. | *"Review an engineering changelist diff for documentation clarity and phrasing."* |
| [`policy-doc-sync`](skills/policy-doc-sync/SKILL.md) | Decodes color-highlighted policy docs, reconciles them with source code comments, and produces clean output. | *"Reconcile a highlighted policy doc with source code comments."* |
| [`api-diagram-maintainer`](skills/api-diagram-maintainer/SKILL.md) | Runs and repairs scripts that generate large API tree diagrams linked to reference documentation. | *"Inspect a diagram generation log and fix broken reference links."* |

### Phase 2: Agent-consumable docs and the feedback loop

Run the triage and resolution loop in sequence (`agent-friction-analyzer` → `doc-bug-triage` → `fix-doc-issues`), or escalate to `product-intelligence-friction` when a bug points to a missing product capability rather than a documentation gap.

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`agent-friction-analyzer`](skills/agent-friction-analyzer/SKILL.md) | Mines sanitized agent action logs and chat histories for recurring walls and doc gaps, and files structured bug reports. | *"Analyze agent chat logs for recurring friction points and draft bug reports."* |
| [`doc-bug-triage`](skills/doc-bug-triage/SKILL.md) | Routes documentation and agent-friction bugs to the right team or pod based on domain ownership. | *"Triage a list of doc bugs across the Core API, SDK, and Auth pods."* |
| [`fix-doc-issues`](skills/fix-doc-issues/SKILL.md) | Fixes documentation bugs through 5 quality gates (validity and scope check, source-of-truth verification, seamless integration, adversarial review, and style and SME sign-off) plus a self-improvement check. | *"Fix a documentation bug using the source spec and run an adversarial review."* |

### Phase 3: Product intelligence

Use product intelligence when recurring agent failures reveal missing product features or workflow gaps for product managers.

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`product-intelligence-friction`](skills/product-intelligence-friction/SKILL.md) | Clusters recurring agent capability gaps into sanitized, data-backed product enhancement recommendations for PMs. | *"Review friction logs and propose product enhancements for the PM team."* |

## Requirements and how to use

### What you need to run skills

- **An Agent Skills-compatible client or coding agent:** For example, an AI assistant or CLI tool (such as Claude Code) that reads `SKILL.md` files and supporting files on demand.
- **Input artifacts for the task:** Diffs, changelists, source specs, logs, or bug queues, plus optional domain data such as a pod ownership map or house style guide.
- **Permissions and secrets (for automated runs):** If you run skills in a CLI or CI pipeline, configure only the repository read/comment permissions and API credentials required for that step, and never echo secrets into outputs.

### How to load and run skills

- **Copy into a skills directory:** Copy any `skills/<skill-name>/` directory into your tool's skills folder (commonly `.agents/skills/` or `skills/`).
- **Direct prompt use:** Paste the contents of a `SKILL.md` file into your AI assistant's instructions or system prompt when running that workflow.
- **Keep `SKILL.md` lean:** Store static team rosters, highlight legends, style guides, or helper scripts in `references/` or `scripts/` subdirectories inside the relevant skill folder (see [`skills/doc-bug-triage/references/pod-ownership.md`](skills/doc-bug-triage/references/pod-ownership.md) for an example).
- **Avoid hardcoded local or OS paths:** Keep skill instructions portable across environments rather than relying on machine-specific paths.

### Programmatic use, Claude Code, and pull request checks

In tools such as Claude Code or scripted/CI runners, skills can run non-interactively against local files or a `git diff` rather than manual copy-paste. Keep automated runs fast and non-blocking when a pull request opens:

- **Recommended pull request skills:** Run `changelist-clarity-review` on pull requests that touch documentation or API comments, and run `release-notes-from-diffs` selectively (such as on reference spec changes or a release label).
- **Avoid blocking merges or running heavy sweeps on every pull request:** Keep automated skill checks advisory rather than required merge gates, pass only changed diffs or files, and run batch log analysis (`agent-friction-analyzer`, `product-intelligence-friction`), queue triage (`doc-bug-triage`), or multi-gate doc edits (`fix-doc-issues`) on demand, on a schedule, or interactively.

## Quick test walkthrough

Use the sample fixtures in `examples/` to test how a skill behaves before running it on live team artifacts. Keep test fixtures outside `skills/` so agents do not load sample data during normal runs.

### Test 1: Run changelist-clarity-review on a sample diff

1. Open [`examples/changelist-clarity-review/sample.diff`](examples/changelist-clarity-review/sample.diff).
2. Prompt your assistant with the skill loaded or attached, for example:
   `Use changelist-clarity-review to review examples/changelist-clarity-review/sample.diff for clarity, active voice, and broken links.`
3. Check the output against [`examples/changelist-clarity-review/expected-output.md`](examples/changelist-clarity-review/expected-output.md) to confirm the skill flags passive or unclear phrasing, suggests concrete rewrites, and skips code logic.

### Test 2: Run release-notes-from-diffs on a sample reference diff

1. Open [`examples/release-notes-from-diffs/sample.diff`](examples/release-notes-from-diffs/sample.diff).
2. Prompt your assistant with the skill loaded or attached, for example:
   `Use release-notes-from-diffs to draft release notes from examples/release-notes-from-diffs/sample.diff and flag breaking changes.`
3. Check the output against [`examples/release-notes-from-diffs/expected-output.md`](examples/release-notes-from-diffs/expected-output.md) to confirm breaking changes appear first, additive updates are separated, and unverified items are noted explicitly.

## Validation and CI

Run the local structural validator before opening a pull request:

```bash
python scripts/validate_skills.py
```

The validator checks:

- Valid YAML frontmatter with required `name` (kebab-case) and `description` fields in every `skills/*/SKILL.md`.
- Required sections (`## When to use`, `## Input contract`, `## Steps`, `## Gotchas`).
- Valid relative Markdown links in `README.md` and `skills/**/*.md`.
- Directory alignment between `name` in frontmatter and the parent folder name.

GitHub Actions runs this check automatically via `.github/workflows/validate-skills.yml`.

## License

MIT
