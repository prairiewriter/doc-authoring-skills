# Internal authoring agent skills

A collection of eight modular AI agent skills following the [Agent Skills specification](https://agentskills.io), inspired by Tom Johnson's talk *"Building SKILLs to help automate internal authoring workflows."*

Each skill is a self-contained `SKILL.md` file with YAML frontmatter designed for progressive disclosure. Agents read only the `name` and `description` first, and load the full instructions when the task matches.

## Related skill

- **[`prairiewriter/api-changelog-skill`](https://github.com/prairiewriter/api-changelog-skill):** Drafts API changelog entries by comparing two versions of an OpenAPI specification using deterministic diff tooling (`oasdiff`), verifying findings against source context, and listing anything that could not be verified. Use `release-notes-from-diffs` when working from reference documentation diffs or broader multi-section release notes, and use `api-changelog-skill` when diffing OpenAPI specs directly for changelog entries.

## Skills overview and workflow handoffs

Use the skills in each phase based on your workflow stage and available inputs.

### Phase 1: Automating documentation maintenance

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`release-notes-from-diffs`](skills/release-notes-from-diffs/SKILL.md) | Extrapolates API changes from reference doc diffs, flags breaking changes, and drafts release notes (separating verified facts from unverified items). | *"Compare two API reference snippets and draft release notes checking for breaking changes."* |
| [`changelist-clarity-review`](skills/changelist-clarity-review/SKILL.md) | Reviews incoming engineering changelists (CLs) for clarity, active voice, phrasing, and broken links before docs regenerate. | *"Review an engineering changelist diff for documentation clarity and phrasing."* |
| [`policy-doc-sync`](skills/policy-doc-sync/SKILL.md) | Decodes color-highlighted policy docs, reconciles them with source code comments, and produces clean output. | *"Reconcile a highlighted policy doc with source code comments."* |
| [`api-diagram-maintainer`](skills/api-diagram-maintainer/SKILL.md) | Runs and repairs scripts that generate large API tree diagrams linked to reference documentation. | *"Inspect a diagram generation log and fix broken reference links."* |

### Phase 2: Agent-consumable docs and the feedback loop

Run the triage and resolution loop in sequence—`agent-friction-analyzer` -> `doc-bug-triage` -> `fix-doc-issues`—or escalate to `product-intelligence-friction` when a bug points to a missing product capability rather than a documentation gap.

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`agent-friction-analyzer`](skills/agent-friction-analyzer/SKILL.md) | Mines sanitized agent action logs and chat histories for recurring walls and doc gaps, and files structured bug reports. | *"Analyze agent chat logs for recurring friction points and draft bug reports."* |
| [`doc-bug-triage`](skills/doc-bug-triage/SKILL.md) | Routes documentation and agent-friction bugs to the right team or pod based on domain ownership. | *"Triage a list of doc bugs across the Core API, SDK, and Auth pods."* |
| [`fix-doc-issues`](skills/fix-doc-issues/SKILL.md) | Fixes documentation bugs through 5 quality gates: validity and scope check, source-of-truth verification, seamless integration, adversarial review, and style and SME sign-off. | *"Fix a documentation bug using the source spec and run an adversarial review."* |

### Phase 3: Product intelligence

Use product intelligence when recurring agent failures reveal missing product features or workflow gaps for product managers.

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`product-intelligence-friction`](skills/product-intelligence-friction/SKILL.md) | Clusters recurring agent capability gaps into sanitized, data-backed product enhancement recommendations for PMs. | *"Review friction logs and propose product enhancements for the PM team."* |

## How to use

- **Upload or import into an Agent Skills-compatible client:** Copy any `skills/<skill-name>/` directory into your tool's skills folder (commonly `.agents/skills/` or `skills/`).
- **Direct prompt use:** Paste the contents of a `SKILL.md` file into your AI assistant's instructions or system prompt when running that workflow.
- **Keep skills lean:** Store large team-specific templates, pod rosters, highlight legends, style guides, or helper scripts in optional `references/` or `scripts/` subdirectories inside the relevant skill folder so the core `SKILL.md` stays concise.
- **Avoid hardcoded local or OS paths:** Keep skill instructions portable across environments rather than relying on machine-specific paths.

## Quick test walkthrough

Use the sample fixtures in `examples/` to test how a skill behaves before running it on live team artifacts. Keep test fixtures outside `skills/` so agents do not load sample data during normal runs.

### Test 1: Run `changelist-clarity-review` on a sample diff

1. Open [`examples/changelist-clarity-review/sample.diff`](examples/changelist-clarity-review/sample.diff).
2. Prompt your assistant with the skill loaded or attached, for example:
   `Use changelist-clarity-review to review examples/changelist-clarity-review/sample.diff for clarity, active voice, and broken links.`
3. Check the output against [`examples/changelist-clarity-review/expected-output.md`](examples/changelist-clarity-review/expected-output.md) to confirm the skill flags passive or unclear phrasing, suggests concrete rewrites, and skips code logic.

### Test 2: Run `release-notes-from-diffs` on a sample reference diff

1. Open [`examples/release-notes-from-diffs/sample.diff`](examples/release-notes-from-diffs/sample.diff).
2. Prompt your assistant with the skill loaded or attached, for example:
   `Use release-notes-from-diffs to draft release notes from examples/release-notes-from-diffs/sample.diff and flag breaking changes.`
3. Check the output against [`examples/release-notes-from-diffs/expected-output.md`](examples/release-notes-from-diffs/expected-output.md) to confirm breaking changes appear first, additive updates are separated, and unverified items are noted explicitly.

## License

MIT
