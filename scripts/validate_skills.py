#!/usr/bin/env python3
"""Validate the structure of this repository's agent skills.

Checks (errors fail the run, warnings don't):
  * Each skills/<name>/ folder has a SKILL.md with valid frontmatter.
  * SKILL.md has the sections "When to use", "Input contract", "Steps", and "Gotchas".
  * name matches the folder, uses lowercase letters, digits, and hyphens,
    and is at most 64 characters.
  * description is 1-1024 characters (warning if it lacks "Use when").
  * SKILL.md is at most 500 lines.
  * Text files have no byte order mark (BOM) and no CRLF line endings.
  * Relative Markdown links (outside code) resolve to files that exist.
  * Unified diff fixtures have hunk headers that match their line counts.

Uses only the Python standard library. Run from any directory:
    python3 scripts/validate_skills.py [repo_root]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
TEXT_SUFFIXES = {".md", ".diff", ".py", ".yml", ".yaml"}
TEXT_NAMES = {"LICENSE", ".gitattributes"}
MAX_BODY_LINES = 500
REQUIRED_SECTIONS = ("## When to use", "## Input contract", "## Steps", "## Gotchas")
MAX_NAME = 64
MAX_DESCRIPTION = 1024


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, path: Path, message: str) -> None:
        self.errors.append(f"ERROR {path}: {message}")

    def warn(self, path: Path, message: str) -> None:
        self.warnings.append(f"WARN  {path}: {message}")


def read_text(path: Path, report: Report) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        report.error(path, "file is not valid UTF-8")
        return None


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str]:
    """Return (top-level frontmatter keys, body). Frontmatter is None if invalid."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    fields: dict[str, str] = {}
    current: str | None = None
    for line in text[4:end].split("\n"):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t":
            # Continuation of a folded or literal value, or a nested key.
            if current and fields.get(current) is not None and not re.match(r"^\s+[\w-]+:", line):
                fields[current] = (fields[current] + " " + line.strip()).strip()
            continue
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if value in (">", "|", ">-", "|-"):
            value = ""
        fields[key.strip()] = value
        current = key.strip()
    return fields, text[end + 5 :]


def check_skill(skill_dir: Path, root: Path, report: Report) -> None:
    skill_file = skill_dir / "SKILL.md"
    rel = skill_file.relative_to(root)
    if not skill_file.is_file():
        report.error(skill_dir.relative_to(root), "missing SKILL.md")
        return
    text = read_text(skill_file, report)
    if text is None:
        return
    fields, body = parse_frontmatter(text)
    if fields is None:
        report.error(rel, "missing or unterminated YAML frontmatter")
        return

    name = fields.get("name", "")
    if not name:
        report.error(rel, "frontmatter is missing 'name'")
    else:
        if not NAME_RE.match(name):
            report.error(rel, f"name '{name}' must use lowercase letters, digits, and single hyphens")
        if len(name) > MAX_NAME:
            report.error(rel, f"name is {len(name)} characters; maximum is {MAX_NAME}")
        if name != skill_dir.name:
            report.error(rel, f"name '{name}' does not match folder '{skill_dir.name}'")

    description = fields.get("description", "")
    if not description:
        report.error(rel, "frontmatter is missing 'description'")
    else:
        if len(description) > MAX_DESCRIPTION:
            report.error(rel, f"description is {len(description)} characters; maximum is {MAX_DESCRIPTION}")
        if "Use when" not in description:
            report.warn(rel, "description should say when to use the skill ('Use when ...')")

    line_count = text.count("\n")
    if line_count > MAX_BODY_LINES:
        report.error(rel, f"{line_count} lines; keep SKILL.md under {MAX_BODY_LINES}")
    for section in REQUIRED_SECTIONS:
        if section not in body:
            report.error(rel, f"missing required section '{section}'")


def check_text_file(path: Path, root: Path, report: Report) -> None:
    rel = path.relative_to(root)
    data = path.read_bytes()
    if data.startswith(b"\xef\xbb\xbf"):
        report.error(rel, "file starts with a byte order mark (BOM)")
    if b"\r\n" in data:
        report.error(rel, "file has CRLF line endings; use LF")
    if data and not data.endswith(b"\n"):
        report.warn(rel, "file does not end with a newline")


def check_links(path: Path, root: Path, report: Report) -> None:
    text = read_text(path, report)
    if text is None:
        return
    in_fence = False
    for number, line in enumerate(text.split("\n"), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = INLINE_CODE_RE.sub("", line)  # links inside code spans are sample text
        for target in LINK_RE.findall(line):
            if re.match(r"^(https?:|mailto:|#)", target):
                continue
            file_part = target.split("#", 1)[0]
            if not file_part:
                continue
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                report.error(path.relative_to(root), f"line {number}: broken link '{target}'")


def check_diff(path: Path, root: Path, report: Report) -> None:
    text = read_text(path, report)
    if text is None:
        return
    rel = path.relative_to(root)
    lines = text.splitlines()
    index = 0
    hunks = 0
    while index < len(lines):
        match = HUNK_RE.match(lines[index])
        if not match:
            index += 1
            continue
        hunks += 1
        expected_old = int(match.group(2) or 1)
        expected_new = int(match.group(4) or 1)
        old = new = 0
        index += 1
        while index < len(lines) and not lines[index].startswith(("@@", "diff --git")):
            marker = lines[index][:1]
            if marker == " ":
                old += 1
                new += 1
            elif marker == "-":
                old += 1
            elif marker == "+":
                new += 1
            elif lines[index] == "":
                # A fully empty line is a context line whose leading space was trimmed.
                report.error(rel, f"line {index + 1}: empty line inside a hunk; context lines must start with a space")
            index += 1
        if (old, new) != (expected_old, expected_new):
            report.error(
                rel,
                f"hunk {hunks} header says -{expected_old} +{expected_new} but contains -{old} +{new}",
            )
    if hunks == 0:
        report.error(rel, "no hunks found")


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else Path(__file__).resolve().parent.parent).resolve()
    report = Report()

    skills_root = root / "skills"
    if not skills_root.is_dir():
        report.error(Path("skills"), "folder not found")
    else:
        for skill_dir in sorted(p for p in skills_root.iterdir() if p.is_dir()):
            check_skill(skill_dir, root, report)

    for path in sorted(root.rglob("*")):
        parts = path.relative_to(root).parts
        if ".git" in parts or parts[:2] == ("tests", "results") or not path.is_file():
            continue  # tests/results holds local live-run output that Git ignores
        if path.suffix in TEXT_SUFFIXES or path.name in TEXT_NAMES:
            check_text_file(path, root, report)
        if path.suffix == ".md":
            check_links(path, root, report)
        if path.suffix == ".diff":
            check_diff(path, root, report)

    for message in report.warnings + report.errors:
        print(message)
    checked = len(list((root / "skills").glob("*/SKILL.md"))) if skills_root.is_dir() else 0
    print(f"Checked {checked} skills: {len(report.errors)} error(s), {len(report.warnings)} warning(s).")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
