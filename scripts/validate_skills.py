#!/usr/bin/env python3
"""Validate SKILL.md frontmatter, required sections, and relative Markdown links."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
REQUIRED_SECTIONS = [
    "## When to use",
    "## Input contract",
    "## Steps",
    "## Gotchas",
]
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str]:
    """Parse minimal YAML frontmatter (supports single-line and folded/literal blocks)."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    raw = text[4:end]
    body = text[end + 5:]
    data: dict[str, str] = {}
    current_key: str | None = None
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace() and current_key:
            data[current_key] = (data[current_key] + " " + line.strip()).strip()
            continue
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in (">", "|", ">-", "|-"):
            val = ""
        data[key] = val
        current_key = key
    return data, body


def check_relative_links(md_path: Path, text: str, errors: list[str]) -> None:
    """Verify relative Markdown links resolve to existing files or directories."""
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_path = target.split("#", 1)[0]
        if not target_path:
            continue
        resolved = (md_path.parent / target_path).resolve()
        if not resolved.exists():
            errors.append(f"{md_path.relative_to(ROOT)}: broken relative link '{target}'")


def main() -> int:
    errors: list[str] = []

    if not SKILLS_DIR.exists():
        print("ERROR: skills/ directory not found", file=sys.stderr)
        return 1

    skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    if not skill_files:
        print("ERROR: no skills/*/SKILL.md files found", file=sys.stderr)
        return 1

    for path in skill_files:
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8")
        fm, body = parse_frontmatter(text)
        if fm is None:
            errors.append(f"{rel}: missing or malformed YAML frontmatter")
            continue

        name = fm.get("name", "")
        if not re.fullmatch(r"[a-z0-9-]+", name):
            errors.append(f"{rel}: invalid or missing frontmatter 'name' ({name!r})")
        elif name != path.parent.name:
            errors.append(f"{rel}: frontmatter name '{name}' does not match folder '{path.parent.name}'")

        if not fm.get("description", "").strip():
            errors.append(f"{rel}: missing frontmatter 'description'")

        for section in REQUIRED_SECTIONS:
            if section not in body:
                errors.append(f"{rel}: missing required section '{section}'")

        check_relative_links(path, body, errors)

    readme = ROOT / "README.md"
    if readme.exists():
        check_relative_links(readme, readme.read_text(encoding="utf-8"), errors)

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    print(f"OK: validated {len(skill_files)} skills and relative links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
