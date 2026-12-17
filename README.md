# Internal Authoring Agent Skills

A collection of 8 modular AI agent skills following the [Agent Skills specification](https://agentskills.io), adapted from Tom Johnson's talk *"Building SKILLs to help automate internal authoring workflows."*

Each skill is a self-contained `SKILL.md` file with YAML frontmatter designed for progressive disclosure. Agents read only the `name` and `description` first, loading the full instructions when the task matches.

## Skills Overview

### Phase 1: Automating documentation maintenance

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`release-notes-from-diffs`](skills/release-notes-from-diffs/SKILL.md) | Extrapolates API changes from reference doc diffs, flags breaking changes, and drafts release notes. | *"Compare these two API reference snippets and draft release notes checking for breaking changes."* |
| [`changelist-clarity-review`](skills/changelist-clarity-review/SKILL.md) | Reviews incoming engineering changelists (CLs) for clarity, phrasing, and broken links before docs regenerate. | *"Review this engineering changelist diff for documentation clarity and phrasing."* |
| [`policy-doc-sync`](skills/policy-doc-sync/SKILL.md) | Decodes color-highlighted policy docs, reconciles them with source code comments, and produces clean output. | *"Reconcile this highlighted policy doc with these source code comments."* |
| [`api-diagram-maintainer`](skills/api-diagram-maintainer/SKILL.md) | Runs and repairs scripts that generate large API tree diagrams linked to reference documentation. | *"Inspect this diagram generation log and fix the broken reference links."* |

### Phase 2: Agent-consumable docs and the feedback loop

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`agent-friction-analyzer`](skills/agent-friction-analyzer/SKILL.md) | Mines agent action logs and chat histories for recurring walls and doc gaps, filing structured bug reports. | *"Analyze these agent chat logs for recurring friction points and draft bug reports."* |
| [`doc-bug-triage`](skills/doc-bug-triage/SKILL.md) | Routes documentation and agent-friction bugs to the right team or pod based on domain ownership. | *"Triage this list of doc bugs across the Core API, SDK, and Auth pods."* |
| [`fix-doc-issues`](skills/fix-doc-issues/SKILL.md) | Fixes doc bugs through 5 quality gates: validity check, source-of-truth verification, seamless integration, adversarial review, and SME sign-off. | *"Fix this documentation bug using the source spec and run an adversarial review."* |

### Phase 3: Product intelligence

| Skill | Purpose | Example trigger |
| :--- | :--- | :--- |
| [`product-intelligence-friction`](skills/product-intelligence-friction/SKILL.md) | Clusters recurring agent capability gaps into data-backed product enhancement recommendations for PMs. | *"Review these friction logs and propose product enhancements for the PM team."* |

## How to Use

- **Upload / import into an Agent Skills-compatible client:** Copy any `skills/<skill-name>/` directory into your tool's skills folder (commonly `.agents/skills/` or `skills/`).
- **Direct prompt use:** Paste the contents of a `SKILL.md` file into your AI assistant's instructions or system prompt when running that workflow.
- **Keep skills lean:** Store large templates, style guides, or helper scripts in optional `references/` or `scripts/` subdirectories inside the relevant skill folder so the core `SKILL.md` stays concise.

## License

MIT
